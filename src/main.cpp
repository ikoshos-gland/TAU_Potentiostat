#include <Wire.h>
#include <Adafruit_MCP4725.h>
#include <Adafruit_ADS1X15.h>

// ESP32-S3 Hardware objects
Adafruit_MCP4725 dac;
Adafruit_ADS1115 ads;
hw_timer_t *timer = NULL;

#define BOARD_NAME "ESP32-S3"
#define BAUD_RATE  115200
#define NB_PARAM   6
#define NB_PARAM1 5
#define COMMA ','
#define EQUAL '='

#define IDDLE_STATE     0
#define ACTIVE_STATE    1

#define CODE_STEP       1
#define MAX_DAC      4095         // Maximum code for DAC (12-bit)
#define DAC_VZERO       0
#define DAC_V1V65    2048
#define V5V             5.00

// I2C Pins for ESP32-S3
// IMPORTANT: Verify these match your physical wiring!
// Common options: GPIO 8/9 (some boards) or GPIO 21/22
#define I2C_SDA  21
#define I2C_SCL  22

// I2C Addresses
#define MCP4725_ADDR 0x60
#define ADS1115_ADDR 0x48

#define PERIOD        10  // Default period (overridden by params)
#define PIN_MARK       4  // To synchronise an Oscilloscope
#define PIN_CELL_CTRL  5  // Cell on/off control

// ADS1115 timing constraint: 860 SPS max = ~1163µs per sample
// With I2C overhead, minimum safe period is 1500µs
#define MIN_PERIOD_US  1500

// Forward declarations for ISR functions
void IRAM_ATTR ISR_State1(void);
void IRAM_ATTR ISR_State(void);

// Timer helper functions for ESP32 Arduino Core version compatibility
// Detects v3.0+ API vs older v2.x API at compile time
#if ESP_ARDUINO_VERSION >= ESP_ARDUINO_VERSION_VAL(3, 0, 0)
  // ESP32 Arduino Core v3.0+ API
  inline void setupTimer(void (*isr)(void), unsigned long period_us) {
    timer = timerBegin(1000000);  // 1 MHz frequency
    timerAttachInterrupt(timer, isr);
    timerAlarm(timer, period_us, true, 0);
  }
#else
  // ESP32 Arduino Core v2.x API (espressif32 @ ^6.x)
  inline void setupTimer(void (*isr)(void), unsigned long period_us) {
    timer = timerBegin(0, 80, true);  // Timer 0, prescaler 80 = 1MHz
    timerAttachInterrupt(timer, isr, true);
    timerAlarmWrite(timer, period_us, true);
    timerAlarmEnable(timer);
  }
#endif

#define DELAY_1s     1000
#define DELAY_1ms    1000
#define DELAY_BLK     200
#define PER_BLK       512

#define MIN_CYCLE       1
#define MAX_CYCLE       1
#define MAX_CYCLE1       3

#define ERROR_INDEX     -1   // Indicateur d'erreur si l'entrée de la chaîne de caractères n'est pas une de celles qui est attendue
#define OK              true // Simple transposition du booléen true
#define ERROR_INPUT     false// Idem pour false

unsigned long time_init, time_final ;
int cur[11*1024] ;
int val[MAX_CYCLE1][10153] ;
int  index_acq1, index_acq1_up[MAX_CYCLE1], index_acq1_up1[MAX_CYCLE1], index_acq1_down[MAX_CYCLE1], index_acq1_down1[MAX_CYCLE1] ;
int code_DAC1, code_DAC1_vstart , code_DAC1_vstop,code_DAC1_vstop1 ;
int code_DAC1_end[MAX_CYCLE1] ;
unsigned long param1[NB_PARAM1] ;

int i, index_acq, index_acq_cycle ;
int nb_cycle, i_cycle ;
int code_DAC, code_DAC_Estart , code_DAC_Estop, code_DAC_dE, code_DAC_Esw ;
int i_ph, nb_ech, nb_ph;
int code_high, code_low, code_DAC_end[MAX_CYCLE] ;
int i_blk, code_step ;

volatile boolean State = IDDLE_STATE; // for the ISR subroutine
volatile byte  counter = 0;

int received_length, received_pos_comma, received_pos_equal ;
unsigned long param[NB_PARAM] ;
unsigned long period ;
String received, received_param ;
boolean status_input ; 
boolean status_input_param ;
boolean status_input_acq ;
boolean blk, ox ;

boolean choix;

/****************************************************************************/
/*              Setup pins                                                  */
/****************************************************************************/
void setup(void) {
  Serial.begin(BAUD_RATE);
  delay(3000);  // Wait for USB CDC to initialize

  // GPIO setup
  pinMode(LED_BUILTIN, OUTPUT);    // GPIO48 on ESP32-S3-DevKitC-1
  pinMode(PIN_MARK, OUTPUT);       // Oscilloscope sync
  pinMode(PIN_CELL_CTRL, OUTPUT);       // Cell on/off control
  digitalWrite(PIN_CELL_CTRL, LOW);

  /****************************************************************************/
  /*              Setup I2C and peripherals                                   */
  /****************************************************************************/
  Wire.begin(I2C_SDA, I2C_SCL);
  Wire.setClock(400000);  // 400kHz I2C

  // MCP4725 DAC initialization
  if (!dac.begin(MCP4725_ADDR, &Wire)) {
    Serial.println("ERROR: MCP4725 not found at 0x60");
  }

  // ADS1115 ADC initialization
  if (!ads.begin(ADS1115_ADDR, &Wire)) {
    Serial.println("ERROR: ADS1115 not found at 0x48");
  }
  ads.setGain(GAIN_ONE);                  // ±4.096V range
  ads.setDataRate(RATE_ADS1115_860SPS);   // Fast sampling (860 SPS)

  State = IDDLE_STATE;

  /****************************************************************************/
  /*              Print message and wait                                      */
  /****************************************************************************/
  delay(DELAY_1s);

  status_input        = ERROR_INPUT ;
  status_input_param  = ERROR_INPUT ;
  status_input_acq    = ERROR_INPUT ;

  choix=true;
  Serial.println("Ready!");
}

/****************************************************************************/
/*    The main program will print the data to the Arduino Serial Monitor    */
/****************************************************************************/

void loop(void) {
  time_init = micros();
  /****************************************************************************/
  /*              Test input character                                        */
  /****************************************************************************/
  if (Serial.available() > 0) { // If Serial data available
    received = Serial.readString() ;       // Get Serial string
 
    if (received=="SquareWave"){
        choix=false;
      }
    if (received=="VoltaCyclique"){
          choix=true;
      }
      
    
    if (choix==false){
    /********************************************************************/
    /*            SET parameters command                                */
    /********************************************************************/
   
    if ( received != "ACQ" && received != "BOARD" ) {
      for ( i = 0 ; i < NB_PARAM ; i++) {     
        received_length = received.length() ;
        received_pos_comma  = received.indexOf(COMMA) ;
        received_param = received.substring(0, received_pos_comma) ;
        param[i] = received_param.toInt() ;
        received = received.substring(received_pos_comma + 1, received_length);
      } 
      code_DAC_Estart = param[0] ;
      code_DAC_Estop  = param[1]  ;
      code_DAC_dE     = param[2] ;
      code_DAC_Esw    = param[3] ;
      period          = param[4] ;
      nb_ech          = param[5] ;
      nb_ph = abs(round((float)((float)param[1] - (float)param[0])/((float)code_DAC_dE))) ;
      //Serial.println(nb_ph);
     }
      
    /********************************************************************/
    /*            BOARD command                                         */
    /********************************************************************/
    else if(received == "BOARD") {
      Serial.println(BOARD_NAME) ;     // send the board type to the Pyhon script  
    }   
     
    /********************************************************************/
    /*            ACQ command (Square Wave Voltammetry)                 */
    /********************************************************************/
    else if(received == "ACQ") {
      // Enforce minimum period for ADS1115 (860 SPS max)
      if (period < MIN_PERIOD_US) {
        period = MIN_PERIOD_US;
        Serial.println("Warning: Period too short for ADS1115, set to 1500us");
      }

      // Setup timer with version-compatible helper
      setupTimer(&ISR_State1, period);

      digitalWrite(LED_BUILTIN, HIGH) ;
      digitalWrite(PIN_CELL_CTRL, HIGH) ; // Switch on the cell
      //time_final = micros();
      delayMicroseconds(DELAY_1ms);

      dac.setVoltage(code_DAC_Estart, false) ;
      delay(2*DELAY_1s) ;
      //Serial.print("code_DAC_Estart = ") ;Serial.println(code_DAC_Estart) ;
      //Serial.print("code_DAC_Estop  = ") ;Serial.println(code_DAC_Estop) ;
      
      /********************************************************************/
      /*            Loop for the acquisition                              */
      /********************************************************************/
      nb_cycle = 1 ;

/********************************************************************/
/*           Acquisition starts                                     */
/********************************************************************/ 
      index_acq = 0 ;
      
      State = IDDLE_STATE ;  
      for ( i_ph = 0 ; i_ph < nb_ph ; i_ph++ ) {
        counter = 0 ;
        code_high = code_DAC_Estart + i_ph * code_DAC_dE + code_DAC_Esw ;
        code_low  = code_high - 2 * code_DAC_Esw ;
        dac.setVoltage(code_high, false);
        digitalWrite(PIN_MARK, !digitalRead(PIN_MARK));
        while ( counter < nb_ech ) {
          while (State == IDDLE_STATE) ;
          State = IDDLE_STATE ;
          cur[index_acq] = ads.readADC_Differential_0_1() ;
          index_acq++ ;
        }
        counter = 0 ;
        dac.setVoltage(code_low, false);
        while ( counter < nb_ech ) {
          while (State == IDDLE_STATE) ;
          State = IDDLE_STATE ;
          cur[index_acq] = ads.readADC_Differential_0_1() ;
          index_acq++ ;
        }
        index_acq_cycle = index_acq - 1;
        //Serial.println(index_acq_cycle) ;
      }
      
      /********************************************************************/
      /*           Loop for printing Data on Serial link                  */
      /********************************************************************/
        blk = true ;                 
        for ( i = 0 ; i <= index_acq_cycle ; i++ ) {
          i_blk = i % PER_BLK ;
          if (i_blk == 0) {
            digitalWrite(LED_BUILTIN, blk); // To show Serial link transfert
            blk = !blk ;
          }
            delay(3);
            Serial.println(cur[i]);
        }
        digitalWrite(PIN_CELL_CTRL, LOW) ;  // Switch off the cell
        digitalWrite(LED_BUILTIN, LOW) ;
        
    }
    
  }
  if(choix==true){
/*********************************** volta****************************************************/
 /********************************************************************/
    /*            SET parameters command                                */
    /********************************************************************/
    if ( received != "ACQ" && received != "BOARD" ) {

      for ( i = 0 ; i < NB_PARAM1 ; i++) { 
        received_length = received.length() ;
        received_pos_comma  = received.indexOf(COMMA) ;
        received_param = received.substring(0, received_pos_comma) ;
        param1[i] = received_param.toInt() ;
        received = received.substring(received_pos_comma + 1, received_length);
      } 
      if ( param1[1] > param1[2]) { // We start with Oxydation
        code_step = CODE_STEP ;
        ox = true ;    
      }
      else {
        code_step = - CODE_STEP ;
        ox = false ;
      }
    }

    /********************************************************************/
    /*            BOARD command                                         */
    /********************************************************************/
    else if(received == "BOARD") {
      Serial.println(BOARD_NAME) ;     // send the board type to the Pyhon script  
    }   
     
    /********************************************************************/
    /*            ACQ command (Cyclic Voltammetry)                      */
    /********************************************************************/
    else if(received == "ACQ") {
      period = param1[4] ;

      // Enforce minimum period for ADS1115 (860 SPS max)
      if (period < MIN_PERIOD_US) {
        period = MIN_PERIOD_US;
        Serial.println("Warning: Period too short for ADS1115, set to 1500us");
      }

      // Setup timer with version-compatible helper
      setupTimer(&ISR_State, period);

      digitalWrite(LED_BUILTIN, HIGH) ;
      //time_final = micros();
      delayMicroseconds(DELAY_1ms);

      code_DAC1_vstart = param1[1] ;
      code_DAC1_vstop  = param1[2]  ;
      code_DAC1_vstop1  = param1[3]  ;
      dac.setVoltage(code_DAC1_vstart, false) ;
      delay(2*DELAY_1s) ;
      //Serial.print("code_DAC1_vstart = ") ;Serial.println(code_DAC1_vstart) ;
      //Serial.print("code_DAC1_vstop  = ") ;Serial.println(code_DAC1_vstop) ;
      
      /********************************************************************/
      /*            Loop for firt part of the cycle                       */
      /********************************************************************/
      nb_cycle = param1[0] ;
      if( nb_cycle > 3) nb_cycle = 3 ;
      switch (nb_cycle) {
        case 1:
          code_DAC1_end[0] = code_DAC1_vstart ;
          break;
        case 2:
          code_DAC1_end[0] = code_DAC1_vstart - code_step ;
          code_DAC1_end[1] = code_DAC1_vstart ;
          break;
        case 3:
          code_DAC1_end[0] = code_DAC1_vstart - code_step ;
          code_DAC1_end[1] = code_DAC1_vstart - code_step ;
          code_DAC1_end[2] = code_DAC1_vstart ;
          break;
      }

/********************************************************************/
/*           Cycle starts in Oxydation                              */
/********************************************************************/ 
      if (ox == true) {
        for (i_cycle = 0 ; i_cycle < nb_cycle ; i_cycle++) {
          index_acq1 = 0 ;   
          
          for ( code_DAC1 = code_DAC1_vstart; code_DAC1 >= code_DAC1_vstop ; code_DAC1 -= CODE_STEP ) {
            while (State == IDDLE_STATE) ;
            State = IDDLE_STATE ;
            dac.setVoltage(code_DAC1, false);
            val[i_cycle][index_acq1] = ads.readADC_Differential_0_1();
            index_acq1 +=1 ;
          }
          index_acq1_down[i_cycle] = index_acq1 - 1;
      
      /********************************************************************/
      /*            Loop for second part of the cycle                     */
      /********************************************************************/     
          for ( code_DAC1 = code_DAC1_vstop ; code_DAC1 <= code_DAC1_vstop1 ; code_DAC1 += CODE_STEP ){
            while (State == IDDLE_STATE) ;
            State = IDDLE_STATE ;
            dac.setVoltage(code_DAC1, false);
            val[i_cycle][index_acq1] = ads.readADC_Differential_0_1();
            index_acq1 +=1 ;
          }
          index_acq1_up[i_cycle] = index_acq1 - 1 ;
        
        /************************************************************/
        for ( code_DAC1 = code_DAC1_vstop1; code_DAC1 >= code_DAC1_end[0] ; code_DAC1 -= CODE_STEP ) {
            while (State == IDDLE_STATE) ;
            State = IDDLE_STATE ;
            dac.setVoltage(code_DAC1, false);
            val[i_cycle][index_acq1] = ads.readADC_Differential_0_1();
            index_acq1 +=1 ;
          }
          index_acq1_down1[i_cycle] = index_acq1 - 1;
        }
    
      /********************************************************************/
      /*           Loop for printing Data on Serial link                  */
      /********************************************************************/

        blk = true ; 
        for ( i_cycle = 0 ; i_cycle < nb_cycle ; i_cycle++ ) {                 
          for ( i = 0 ; i <= index_acq1_down1[i_cycle] ; i += CODE_STEP ) {
            if ( i <= index_acq1_down[i_cycle] ) {
              code_DAC1 = code_DAC1_vstart - i ;
            }
            else if(i>index_acq1_down[i_cycle] and i<=index_acq1_up[i_cycle]){
              code_DAC1 = code_DAC1_vstop + (i - index_acq1_down[i_cycle] - 1) ;
            }
            else{
              code_DAC1 = code_DAC1_vstop1 - (i - index_acq1_up[i_cycle] - 1) ;
            }
            i_blk = i % PER_BLK ;
            if (i_blk == 0) {
              digitalWrite(LED_BUILTIN, blk); // To show Serial link transfert
              blk = !blk ;
            }
            delay(3);
            Serial.print(code_DAC1);Serial.print(",");Serial.println(val[i_cycle][i]);

          }
        }
      }

/********************************************************************/
/*           Cycle starts in Reduction                              */
/********************************************************************/      
      else {
        for (i_cycle = 0 ; i_cycle < nb_cycle ; i_cycle++) {
          index_acq1 = 0 ; 
            
          for ( code_DAC1 = code_DAC1_vstart; code_DAC1 < code_DAC1_vstop ; code_DAC1 += CODE_STEP ) {
            while (State == IDDLE_STATE) ;
            State = IDDLE_STATE ;
            dac.setVoltage(code_DAC1, false);
            val[i_cycle][index_acq1] = ads.readADC_Differential_0_1();
            index_acq1 +=1 ;
          }
          index_acq1_up[i_cycle] = index_acq1  - 1;
      
      /********************************************************************/
      /*            Loop for second part of the cycle                     */
      /********************************************************************/     
          for ( code_DAC1 = code_DAC1_vstop ; code_DAC1 > code_DAC1_vstop1; code_DAC1 -= CODE_STEP ){
            while (State == IDDLE_STATE) ;
            State = IDDLE_STATE ;
            dac.setVoltage(code_DAC1, false);
            val[i_cycle][index_acq1] = ads.readADC_Differential_0_1();
            index_acq1 +=1 ;
          }
          index_acq1_down[i_cycle] = index_acq1 - 1 ;

/***********************************************************************/
           for ( code_DAC1 = code_DAC1_vstop1; code_DAC1 <= code_DAC1_end[0]  ; code_DAC1 += CODE_STEP ) {
            while (State == IDDLE_STATE) ;
            State = IDDLE_STATE ;
            dac.setVoltage(code_DAC1, false);
            val[i_cycle][index_acq1] = ads.readADC_Differential_0_1();
            index_acq1 +=1 ;
          }
          index_acq1_up1[i_cycle] = index_acq1  - 1;


          
        }
      /********************************************************************/
      /*           Loop for printing Data on Serial link                  */
      /********************************************************************/
        blk = true ; 

        for ( i_cycle = 0 ; i_cycle < nb_cycle ; i_cycle++ ) {                 
          for ( i = 0 ; i <= index_acq1_up1[i_cycle] ; i += CODE_STEP ) {
            if ( i <= index_acq1_up[i_cycle] ) {
              code_DAC1 = code_DAC1_vstart + i*CODE_STEP ;
            }
            else if(i>index_acq1_up[i_cycle] and i<=index_acq1_down[i_cycle]) {
              code_DAC1 = code_DAC1_vstop - (i*CODE_STEP - index_acq1_up[i_cycle] - 1) ;
            }
             else {
              code_DAC1 = code_DAC1_vstop1 +(i*CODE_STEP - index_acq1_down[i_cycle] - 1) ;
            }

            
            i_blk = i % PER_BLK ;
            if (i_blk == 0) {
              digitalWrite(LED_BUILTIN, blk); // To show Serial link transfert
              blk = !blk ;
            }
                        delay(3);
            Serial.print(code_DAC1);Serial.print(",");Serial.println(val[i_cycle][i]);
          }

          
         }
      }  
      digitalWrite(LED_BUILTIN, LOW );
      dac.setVoltage(code_DAC1_vstart, false); // DAC pin = A22
    }
    
  }
  }

}
/********************************************************************/
/*     The interrupt will start acquisition using DAC and ADC       */
/********************************************************************/
void IRAM_ATTR ISR_State1(void) {
  State = ACTIVE_STATE ;
  counter++ ;
}

void IRAM_ATTR ISR_State(void) {
  State = ACTIVE_STATE ;
}
