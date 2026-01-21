






import serial, time, math
import time
import numpy as np
import matplotlib.pyplot as plt
import sys
from PyQt5.QtWidgets import * 
from PyQt5.QtGui import * 
from PyQt5.QtCore import * 
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure


#**********************************************************
#* declaratoin de la class qui herite de la class Qwidget *
#**********************************************************
class Fenetre(QWidget):
        def __init__(self): # declaration du constructeur
                #**************************
                # declaration des atribue *
                #**************************
                #self.PORT_ARDUINO = "/dev/cu.usbmodem641"
                #self.PORT_TEENSY  = "/dev/cu.usbmodem6837991"
                #PORT_BOARD = "/dev/cu.usbmodem"         # for MAC CPU
                #self.PORT_BOARD = "COM"                     # for PC CPU
                self.PORT_BOARD="/dev/ttyACM"                # for linux (ESP32-S3)
                self.BAUD_RATE =  115200
                self.TIME_OUT = 30
                self.MINUTE   = 60
                self.index_file=0
                self.index_acq=0
                self.EMPTY    = ""
                self.BOARD    = "BOARD"
                #************************************************
                self.ACQ      = "ACQ"
                self.CMD_ACQ  ="  = Start Acquisition"
                #************************************************
                self.CMD      = "CMD"
                self.CMD_CMD  = "  = Pr Commands available"
                #************************************************
                self.FILE     = "FILE"
                self.CMD_FILE = " = Set File index"
                #************************************************
                self.PAR      = "PAR"
                self.CMD_PAR  = "  = Print Parameters"
                #************************************************
                self.TRA      = "TRA"
                self.CMD_TRA  = "  = Plot the acquisition data"
                #************************************************
                self.RTIA     = "RTIA"
                self.CMD_RTIA = " = Set RTIA value"
                #************************************************
                self.UNIT     = "UNIT"
                self.CMD_UNIT = " = Set current unit value"
                #************************************************
                self.SET      = "SET"
                self.DEF      = ""
                #************************************************
                self.MODE      = "MODE"
                self.CMD_MODE  = " = Select number of summing samples"
                #************************************************
                self.EXIT     = "EXIT"
                self.CMD_EXIT = " = Exit the script "
                #************************************************
                
                self.sauvegarde=""
                self.fichier=""
                
                
                self.CMD_KEY = {self.ACQ: self.CMD_ACQ, self.CMD: self.CMD_CMD, self.FILE: self.CMD_FILE, self.PAR: self.CMD_PAR, self.TRA: self.CMD_TRA, self.RTIA: self.CMD_RTIA, self.UNIT: self.CMD_UNIT, self.DEF: self.EMPTY, self.MODE: self.CMD_MODE, self.EXIT: self.CMD_EXIT}
                self.CMD_AVA = {self.ACQ: self.CMD_ACQ, self.CMD: self.CMD_CMD, self.FILE: self.CMD_FILE, self.PAR: self.CMD_PAR, self.TRA: self.CMD_TRA, self.RTIA: self.CMD_RTIA, self.UNIT: self.CMD_UNIT, self.DEF: self.EMPTY, self.MODE: self.CMD_MODE, self.EXIT: self.CMD_EXIT}
                self.CMD_AVA.pop(self.ACQ) # Command ACQ not available at start up
                self.CMD_AVA.pop(self.TRA) # Command TRA not available at start up
                #print(CMD_AVA)
                self.cmd_code = self.EMPTY
                
                self.BOARD_DETECTED = " board detected on "
                self.ESP32   = "ESP32-S3"
                self.NEW_LINE = "\n"
                self.COMMA    = ","
                self.ACQ_START  = "Acquisition Started"
                self.ACQ_END    = "Acquisition Ended "
                self.TRA_START  = "Tracing Started "
                self.TRA_END    = "Tracing Ended "
                self.INVITE = ">>"
                self.QUOTE  = '"'
                self.EQUAL  = '='
                self.UNDEFINED = "-"
                self.WARNING = [self.EMPTY,self.EMPTY,self.EMPTY,self.EMPTY,self.EMPTY,self.EMPTY,self.EMPTY,self.EMPTY]
                self.WARNING[0]  ="********************************************************************" 
                self.WARNING[1]  ="*   WARNING - You have reached the MAXIMUM number of acquisition   *" 
                self.WARNING[2]  ="*   WARNING -    You can't set up a new acquisition right now      *"
                self.WARNING[3]  ="*   WARNING -        Your FILES will be overwritten                *"
                self.WARNING[4]  ="*   WARNING -            Your DATA will be LOST                    *"
                self.WARNING[5]  ="*   WARNING - Consider CLOSING this program and OPENNING it again  *"
                self.WARNING[6]  ="*   WARNING -        The only available Command is TRA             *"
                self.WARNING[7]  ="********************************************************************" + self.NEW_LINE
                self.MAX_ACQ     = 16
                self.NB_PARAM    = 6
                self.DELAY_01s = 0.1
                self.DELAY_1s  = 1
                self.CODE_STEP = 1
                
                # ESP32 with MCP4725 DAC (12-bit) and ADS1115 ADC (16-bit)
                self.QUANT_DAC_ESP32    = 3.3 / 4096          # MCP4725: 3.3V / 12-bit
                self.OFFSET_DAC_ESP32   = 2048.0              # Midpoint for bipolar operation
                self.QUANT_ADC_ESP32    = 4.096 / 32768       # ADS1115: +/-4.096V / 16-bit (GAIN_ONE)
                self.OFFSET_ADC_ESP32   = 0.0                 # ADS1115 is single-ended from 0
                self.COEFF_CONV_ESP32   = 1.51                # inverse of the output voltage divider
                self.CONV_PERIOD_ESP32  = 1.0 * 1000000.      # in order to convert in micros
                self.DELAY_STAB_ESP32   = 2.0

                self.R10k         = 10000.0                   # to be change to the right value
                self.RTIA_ESP32   =  1000000.0                # 1MΩ TIA feedback resistor (R6)
                self.KOHM         =  1000.0
                self.CODE_MAX_RTIA = 255
                self.CODE_MIN_RTIA =  12
                
                self.COEFF_mA     =          1000.0             # scale in mA
                self.COEFF_microA =       1000000.0             # scale in microA
                self.COEFF_nA     =    1000000000.0             # scale in nA
                self.COEFF_pA     = 1000000000000.0             # scale in pA
                
                self.COEFF_mV     =          1000.0
                self.NB_ECH_MAX   = 11 * 1024
                
                #***********************
                #* File name to modify *
                #***********************
                self.FILE_NAME_ESP32   = "testSWV"
                self.FILE_EXTENT = ".txt"
                self.READ_MODE  = "r"
                self.WRITE_MODE = "w"
                self.UTF_8      = "utf-8"
                self.sauvegarde=""
                self.fichier=""
                
                #****************************
                #* Array for data from file 
                #****************************
                self.x = []
                self.y = []
                self.x_data = [[] for i in range(self.MAX_ACQ)]
                self.y_data = [[] for i in range(self.MAX_ACQ)]
                        
                #****************************
                #* Array phases and colors 
                #****************************        
                self.gra_color = ['#2563eb', '#dc2626', '#16a34a']  # Blue, Red, Green
                
                #****************************
                #* Array for PARAMETERS     *
                #****************************
                self.params = [self.UNDEFINED,self.UNDEFINED,self.UNDEFINED,self.UNDEFINED,self.UNDEFINED,self.UNDEFINED]
                self.param  = [[self.UNDEFINED,self.UNDEFINED,self.UNDEFINED,self.UNDEFINED,self.UNDEFINED,self.UNDEFINED] for  i in range(self.MAX_ACQ)]   # maximum 16 sets of parameters
                #*******************************************************#
                self.port_board=""
                self.acq_time=0
                self.cmd_status = False
                #**********************************************************#
                QWidget.__init__(self) # initialisation du qwidget

                # Modern stylesheet
                self.setStyleSheet("""
                    QWidget {
                        background-color: #f8f9fa;
                        font-family: 'Segoe UI', Arial, sans-serif;
                    }
                    QLabel {
                        color: #333333;
                        font-size: 12px;
                    }
                    QLabel#title {
                        font-size: 18px;
                        font-weight: bold;
                        color: #16a34a;
                        padding: 5px;
                    }
                    QLineEdit {
                        padding: 8px;
                        border: 2px solid #e0e0e0;
                        border-radius: 5px;
                        background-color: white;
                        font-size: 12px;
                        min-width: 100px;
                    }
                    QLineEdit:focus {
                        border: 2px solid #16a34a;
                    }
                    QPushButton#startButton {
                        padding: 12px 30px;
                        border: none;
                        border-radius: 6px;
                        font-size: 14px;
                        font-weight: bold;
                        background-color: #16a34a;
                        color: white;
                    }
                    QPushButton#startButton:hover {
                        background-color: #15803d;
                    }
                    QGroupBox {
                        font-size: 12px;
                        font-weight: bold;
                        color: #333333;
                        border: 2px solid #e0e0e0;
                        border-radius: 8px;
                        margin-top: 12px;
                        padding: 10px;
                        background-color: white;
                    }
                    QGroupBox::title {
                        subcontrol-origin: margin;
                        left: 10px;
                        padding: 0 5px;
                    }
                    QMenuBar {
                        background-color: #16a34a;
                        color: white;
                        padding: 5px;
                        font-weight: bold;
                    }
                    QMenuBar::item {
                        background-color: transparent;
                        padding: 5px 10px;
                    }
                    QMenuBar::item:selected {
                        background-color: #15803d;
                    }
                    QMenu {
                        background-color: white;
                        border: 1px solid #e0e0e0;
                    }
                    QMenu::item:selected {
                        background-color: #16a34a;
                        color: white;
                    }
                """)

                # Create input fields
                self.champ = QLineEdit()
                self.champ.setPlaceholderText("0 for /dev/ttyACM0")

                self.champ2 = QLineEdit()
                self.champ2.setPlaceholderText("Default: 1000")

                self.champ3 = QLineEdit()
                self.champ3.setPlaceholderText("Default: mA")

                self.champ5 = QLineEdit()
                self.champ5.setPlaceholderText("Default: testSWV")

                self.champ6 = QLineEdit()
                self.champ6.setPlaceholderText("e.g., 0.6")

                self.champ7 = QLineEdit()
                self.champ7.setPlaceholderText("e.g., -0.2")

                self.champ8 = QLineEdit()
                self.champ8.setPlaceholderText("e.g., 5")

                self.champ9 = QLineEdit()
                self.champ9.setPlaceholderText("e.g., 50")

                self.champ10 = QLineEdit()
                self.champ10.setPlaceholderText("e.g., 0.021")

                self.champ11 = QLineEdit()
                self.champ11.setPlaceholderText("e.g., 20")

                # Figure setup
                self.figure = plt.Figure(figsize=(10, 6), dpi=100, facecolor='#f8f9fa')
                self.figure.set_tight_layout(True)
                self.canvas = FigureCanvas(self.figure)
                self.ax = self.figure.add_subplot(111)

                # Main layout
                mainLayout = QVBoxLayout()
                mainLayout.setContentsMargins(15, 10, 15, 15)
                mainLayout.setSpacing(10)

                # Menu bar
                menubar = QMenuBar()
                fileMenu = menubar.addMenu("File")
                saveAction = QAction("Save Plot", self)
                fileMenu.addAction(saveAction)
                saveAction.triggered.connect(self.save)
                self.image = QImage(self.size(), QImage.Format_RGB32)
                self.image.fill(Qt.white)
                mainLayout.setMenuBar(menubar)

                # Title
                titleLabel = QLabel("Square Wave Voltammetry")
                titleLabel.setObjectName("title")
                titleLabel.setAlignment(Qt.AlignCenter)
                mainLayout.addWidget(titleLabel)

                # Parameters section
                paramsLayout = QHBoxLayout()
                paramsLayout.setSpacing(15)

                # Connection Settings Group
                connGroup = QGroupBox("Connection")
                connLayout = QFormLayout()
                connLayout.setSpacing(8)
                connLayout.addRow("Port Number:", self.champ)
                connLayout.addRow("RTIA (kΩ):", self.champ2)
                connLayout.addRow("Current Unit:", self.champ3)
                connLayout.addRow("File Name:", self.champ5)
                connGroup.setLayout(connLayout)
                paramsLayout.addWidget(connGroup)

                # SWV Parameters Group
                swvGroup = QGroupBox("SWV Parameters")
                swvLayout = QFormLayout()
                swvLayout.setSpacing(8)
                swvLayout.addRow("Start Potential (V):", self.champ6)
                swvLayout.addRow("Final Potential (V):", self.champ7)
                swvLayout.addRow("Increment (mV):", self.champ8)
                swvLayout.addRow("Pulse Height (mV):", self.champ9)
                swvLayout.addRow("Scan Speed (V/s):", self.champ10)
                swvLayout.addRow("Avg. Points:", self.champ11)
                swvGroup.setLayout(swvLayout)
                paramsLayout.addWidget(swvGroup)

                mainLayout.addLayout(paramsLayout)

                # Start button
                self.bouton = QPushButton("Start Acquisition")
                self.bouton.setObjectName("startButton")
                self.bouton.setMinimumHeight(45)
                self.bouton.clicked.connect(self.principal)
                mainLayout.addWidget(self.bouton)

                # Canvas for plot
                mainLayout.addWidget(self.canvas, 1)

                self.setLayout(mainLayout)
                self.setWindowTitle("Square Wave Voltammetry - Potentiostat")
                self.resize(900, 700)
            
        #************************************************************
        #* fonction qui s'excute lors de la fermeture de la fenetre *
        #************************************************************
        def closeEvent(self, event):
            close = QMessageBox() # creation de message box
            close.setText("Are you sure?") # le message qui s'affiche dans la fenetre du message box
            close.setStandardButtons(QMessageBox.Yes | QMessageBox.Cancel) # affichage des message yes et cancel dans la fenetre
            close = close.exec() # excution de la fenetre
            
            #*****************************************************************************************
            #* si on aooui sur yes on fermer la fenetre et la liaison arduino python sinon on ignore *
            #*****************************************************************************************
            if close == QMessageBox.Yes:
                event.accept()
                msg="fin"
                message = msg.encode(self.UTF_8)
                self.Arduino_Serial.write(message)
                time.sleep(self.DELAY_1s) 
                self.Arduino_Serial.close() # fermer la liaison serie entre l'arduino et le pc
            else:
                event.ignore()

        #***************************************************
        #* fonction save pour enregistre l'image du canvas *
        #***************************************************
        def save(self):   
            # sélection du chemin du fichier
            filePath, _ = QFileDialog.getSaveFileName(self, "Save Image", "",
                             "PNG(*.png);;JPEG(*.jpg *.jpeg);;All Files(*.*) ") #  creation de voite de dialog avec le titre save image et le type de fichier a enregistrer 
            # si le chemin du fichier est vide, retour en arrière
            if filePath == "":
                return
            # enregistrement de la toile au chemin souhaité
            self.figure.savefig(filePath)
        #****************************************************************
        #*la fonction se declanche sin il a un evenement sur le clavier *
        #****************************************************************
        def keyPressEvent(self, event):
            #******************************************************************
            #* on verifie si la touche presse est entrer ou retour a la ligne *
            #******************************************************************
            if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter :
                    #************************************************************************************************************************
                    #*on verifie si les champs obligatoire  son rempli on excute la fonction principal sinon on affiche un message d'erreur *
                    #************************************************************************************************************************
                    if (self.champ.text()!="" and self.champ6.text()!="" and self.champ7.text()!="" and self.champ8.text()!="" and self.champ9.text()!="" and self.champ10.text()!=""):
                        self.principal()
                    else:
                        # message d'erreur qui indique que les champs obligatoire ne sont par rempli
                        msg = QMessageBox()
                        msg.setIcon(QMessageBox.Critical)
                        msg.setText("Error")
                        msg.setInformativeText('please enter at least the link port, the number of cycles, the start potential, the two insertion potentials, and the scan speed')
                        msg.setWindowTitle("Error")             
                        msg.exec_()
                        
     #*********************************
     #* Function for board detection  *
     #*********************************
        def board_detection(self):
            global index_acq, board, index_param, nb_sum
            ctrl_while = True

            # on entre dans la boucle on envoi un message Board et on lire les information de l'arduino si on reçoit
            # "ESP32" c'est a dire le nom de la carte on sort de la boucle
            while (ctrl_while):
                    message = self.BOARD.encode(self.UTF_8)
                    self.Arduino_Serial.write(message)
                    time.sleep(2*self.DELAY_1s)
                    received = self.Arduino_Serial.readline()[:-2]  # reads line from ESP32 and strips out NL + CR
                    received_utf8 = received.decode(self.UTF_8)
                    print (received_utf8)
                    if (received_utf8 == self.ESP32):
                            ctrl_while = False      # to break the loop
                            board =  received_utf8
                            print (self.NEW_LINE + board + self.BOARD_DETECTED + self.QUOTE + self.port_board + self.QUOTE + self.NEW_LINE)
                            index_acq   = 0
                            index_param = 0
                            nb_sum      = 1
        #end of board detection function
        
        #*********************************
        #* Function to set up constants  *
        #*********************************
        def set_contants(self):
                global quant_DAC, offset_DAC, quant_ADC, offset_ADC,coeff_conv,conv_period, rtia, delay_stab, gain
                quant_DAC   = self.QUANT_DAC_ESP32
                offset_DAC  = self.OFFSET_DAC_ESP32
                quant_ADC   = self.QUANT_ADC_ESP32
                offset_ADC  = self.OFFSET_ADC_ESP32
                coeff_conv  = self.COEFF_CONV_ESP32
                conv_period = self.CONV_PERIOD_ESP32
                rtia        = self.RTIA_ESP32
                delay_stab  = self.DELAY_STAB_ESP32
                gain        = -1.0
        #end of set_constants function
                        
        #*********************************
        #* Function to set up RTIA       *
        #*********************************
        def set_rtia(self):
                global rtia_val
                #str_rtia = input(" Enter the RTIA value in kΩ (Return => 1000 kΩ) : ")

                #si on entre la valeur de la resistance on la stock quand rtia_val sinon on stock la valeur par default
                str_rtia = self.champ2.text()
                if (str_rtia == self.EMPTY):
                        rtia_val = self.RTIA_ESP32
                else:
                        rtia_val = float(str_rtia) * self.KOHM
        #end of set_rtia function
        
        #*********************************
        #* Function to set up UNIT       *
        #********************************* 
        def set_unit(self):
                global str_unit, c_unit
                #str_unit = input(" Enter the curent unit (mA, uA, nA or pA) (Return => mA) : ")
                str_unit = self.champ3.text()
                #si on entre la l'unité du courant on la stock quand c_unit sinon on stock la valeur par default
                if (str_unit == self.EMPTY or str_unit == "mA"):
                        c_unit = self.COEFF_mA
                elif (str_unit == "uA"):
                        c_unit = self.COEFF_microA
                elif (str_unit == "nA"):
                        c_unit = self.COEFF_nA
                elif (str_unit == "pA"):
                        c_unit = self.COEFF_pA
        #end of set_unit function
                        
        #****************************************
        #* Function test the command received   *
        #****************************************
        def tst_cmd(self,received):
                # on cherche si l'argument est dans le contenaire CMD_AVA puis es qu'il est dans CMD_KEY et on lui donne la valeur approprier au cmd_stuts et cmd_code sinon on ecrit un message d'erreur
                if (received not in self.CMD_AVA):
                        if (received in self.CMD_KEY):
                                print ("Command not available")
                                self.cmd_status = False
                        else:
                                self.cmd_code = self.SET
                                self.cmd_status = True
                else:
                        self.cmd_code = received
                        self.cmd_status = True
        #end of tst_cmd function
                        
        #****************************************
        #* Function to set up acquisition size  *
        #**************************************** 
        def set_acq_size(self):
                global nb_ph, nb_ech, nb_ech_tot
                nb_ph = abs(int(round(float(code_Estart - code_Estop)/float(code_dE))))
                nb_ech_tot = nb_ph * 2 * nb_ech  
                #print (nb_ph, nb_ech_tot)
                if(nb_ech_tot > self.NB_ECH_MAX):
                        print("**************************")
                        print("* ERROR: to many samples *")
                        print("**************************")
                   
        #end of set_acq_size function
                                        
        #***************************************
        #* Function to set up ACQ values       *
        #***************************************
        def set_acq_value(self):
                global code_Estart, code_Estop, code_dE, code_Esw, period, nb_ech
                code_Estart = int(round( Estart/(quant_DAC * gain) + offset_DAC))       # compute the DAC code for Estart
                code_Estop  = int(round(  Estop/(quant_DAC * gain) + offset_DAC))       # compute the DAC code for Estop
                if( code_Estart > code_Estop ):    
                        code_dE  = - int(round(  dE/(self.COEFF_mV * quant_DAC)))                           # compute the DAC code for dE
                        code_Esw = - int(round( Esw/(self.COEFF_mV * quant_DAC)))                           # compute the DAC code for Esw
                else:
                        code_dE  = int(round(  dE/(self.COEFF_mV * quant_DAC)))
                        code_Esw = int(round( Esw/(self.COEFF_mV * quant_DAC)))
                period = int(round(float(abs(code_dE)) * quant_DAC * self.CONV_PERIOD_ESP32/(eq_srate * 2 * nb_ech)))
                #print(period)
                str_Estart = str(code_Estart)   
                str_Estop  = str(code_Estop)    
                str_dE     = str(code_dE)  
                str_Esw    = str(code_Esw) 
                str_period = str(period)        # compute code of period in µs
                str_nb_ech = str(nb_ech)                 
                transmit = str_Estart + self.COMMA + str_Estop + self.COMMA + str_dE + self.COMMA + str_Esw + self.COMMA + str_period + self.COMMA + str_nb_ech
                message = transmit.encode(self.UTF_8)
                self.Arduino_Serial.write(message)
                print ("You Transmitted :", transmit)
                #print ()               
        #end of set_acq_value function
                                        
        #************************************
        #* Function to set up file          *
        #************************************
        def set_up_file(self,board):
                        global file_name, file
                        file_name = self.FILE_NAME_ESP32  
                        self.sauvegarde=self.fichier
                        self.fichier=self.champ5.text()
                        self.index_file+=1

                        if self.fichier == self.EMPTY :     
                            file_name = "testSWV" + str(self.index_file ) + self.FILE_EXTENT 
                            file = open( file_name, self.WRITE_MODE,encoding = self.UTF_8)   # create a new file
                            print(file_name)
                        else:
                            if self.fichier==self.sauvegarde:
                                file_name = self.fichier + str(self.index_file) + self.FILE_EXTENT 
                                file = open( file_name, self.WRITE_MODE,encoding = self.UTF_8)   # createe a new file
                                print(file_name)
                            else:
                                self.index_file=0
                                file_name = self.fichier + self.FILE_EXTENT 
                                file = open( self.fichier+self.FILE_EXTENT, self.WRITE_MODE,encoding = self.UTF_8)   # create a new fileee
        #************************************
        #* Function to handle acquisition   *
        #************************************ 
        def get_acq(self): 
               
                
                global index_acq, index_param
                i_ech = 0
                ctrl_while = True
                nb_minute = 0
                iacq_time = int(self.acq_time - 1) # to avoid a long time out for the serial link
                if (iacq_time > self.MINUTE):
                        nb_minute = (iacq_time//self.MINUTE)
                        for i_sleep in range(nb_minute):
                                time.sleep(self.MINUTE)
                                print("Elapsed time",i_sleep + 1,"minute")
                remaining = int(iacq_time - nb_minute * self.MINUTE) + 1
                print("Remaining ",remaining,"seconds")
                time.sleep(remaining)
                while (ctrl_while):
                        data = self.Arduino_Serial.readline()[:-2]  # reads line from Arduino and stips out NL + CR
                        data_utf8 = data.decode(self.UTF_8)
                        if ( data_utf8 != "" ):                          
                                line = data_utf8
                                #print(index_acq)
                                val_c = (int(line) - offset_ADC) * quant_ADC * coeff_conv * (c_unit/rtia_val) # select COEFF_mA or COEFF_microA                                                
                                self.y_data[index_acq].append(val_c)
                                i_ech = i_ech + 1
                                if (i_ech == nb_ech_tot):
                                        ctrl_while = False
                index_acq   += 1
                index_param += 1

                self.CMD_AVA[self.TRA] = self.CMD_TRA
                self.Arduino_Serial.close()
                #print(CMD_AVA)
        #end of get_acq function
                
        #****************************************
        #* Function to set parameters           *
        #****************************************
        def set_param(self):
                global Estart, Estop, dE, Esw, eq_srate, nb_ech, index_acq
                for i in range(self.NB_PARAM):
                        if (i == 0):
                                if (self.params[i] != self.EMPTY):
                                        self.param[index_acq][0] = self.params[0]
                                else:
                                        self.params[0] = self.param[index_acq - 1][0]
                                        self.param[index_acq][0] = self.params[0]
                                Estart = float(self.params[0])
         
                        elif (i == 1):
                                if (self.params[i] !=self.EMPTY):
                                        self.param[index_acq][1] = self.params[1]
                                else:
                                        self.params[1] = self.param[index_acq - 1][1]
                                        self.param[index_acq][1] = self.params[1]
                                Estop = float(self.params[1])
                        
                        elif (i == 2):
                                if (self.params[i] != self.EMPTY):
                                        self.param[index_acq][2] = self.params[2]
                                else:
                                        self.params[2] = self.param[index_acq - 1][2]
                                        self.param[index_acq][2] = self.params[2]
                                dE = float(self.params[2])
                                
                        elif (i == 3):
                                if (self.params[i] != self.EMPTY):
                                        self.param[index_acq][3] = self.params[3]
                                else:
                                        self.params[3] = self.param[index_acq - 1][3]
                                        self.param[index_acq][3] = self.params[3]
                                Esw = float(self.params[3])        # extracts the Esw in mV
                                
                        elif (i == 4):
                                if (self.params[i] != self.EMPTY):
                                        self.param[index_acq][4] = self.params[4]
                                else:
                                        self.params[4] = self.param[index_acq - 1][4]
                                        self.param[index_acq][4] = self.params[4]
                                eq_srate= float(self.params[4])        # extracts the eq_srate value in V/s
        
                        elif (i == 5) :
                                if (self.params[i] != self.EMPTY):
                                        self.param[index_acq][5] = self.params[5]
                                else:
                                        self.params[5] = self.param[index_acq - 1][5]
                                        self.param[index_acq][5] = self.params[5]
                                nb_ech = int(self.params[5])        # extracts the number of point
                                                                                   
        #print(param[index_acq])
                                                            
        #**************************************
        #* Function to plot acquisition       *
        #**************************************
        def plot_acq (self,index_acq_graph, nb_ph, nb_ech):
                global code_Estart, code_Estop, code_dE, code_Esw, period, str_unit, nb_sum

                self.ax.clear()
                # Modern axis styling
                self.ax.spines['top'].set_visible(False)
                self.ax.spines['right'].set_visible(False)
                self.ax.spines['left'].set_linewidth(1.2)
                self.ax.spines['bottom'].set_linewidth(1.2)
                self.ax.set_facecolor('#ffffff')

                #print(index_acq_graph, nb_ph, nb_ech)
                f_Estart = float(self.param[index_acq_graph][0])
                f_Estop  = float(self.param[index_acq_graph][1])
                if( f_Estart < f_Estop):
                        f_dE =  + float(self.param[index_acq_graph][2])/self.COEFF_mV
                        x = [ (f_Estart + j * f_dE) for j in range(nb_ph)]
                else:
                        f_dE = - float(self.param[index_acq_graph][2])/self.COEFF_mV
                        x = [ (f_Estart + j * f_dE) for j in range(nb_ph)]

                for i_curr in range(3):
                        if (i_curr == 0):
                                y_for = [0 for j in range(nb_ph)]
                                for j in range(nb_ph):
                                        for k in range(nb_sum):
                                                y_for[j] += self.y_data[index_acq_graph][nb_ech - k - 1 + j * 2 * nb_ech]
                                for j in range(nb_ph):
                                        y_for[j]= y_for[j]/nb_sum
                                plt.plot(x, y_for, color=self.gra_color[0],
                                         linewidth=2.0, marker='o', markersize=3, markevery=5,
                                         label="Forward current")
                                self.ax.plot(x, y_for, color=self.gra_color[0],
                                             linewidth=2.0, marker='o', markersize=3, markevery=5,
                                             label="Forward current")

                        elif (i_curr == 1):
                                y_rev = [0 for j in range(nb_ph)]
                                for j in range(nb_ph):
                                        for k in range(nb_sum):
                                                y_rev[j] += self.y_data[index_acq_graph][2*nb_ech - k - 1 + j * 2 * nb_ech]
                                for j in range(nb_ph):
                                        y_rev[j]= y_rev[j]/nb_sum
                                plt.plot(x, y_rev, color=self.gra_color[1],
                                         linewidth=2.0, marker='s', markersize=3, markevery=5,
                                         label="Reverse current")
                                self.ax.plot(x, y_rev, color=self.gra_color[1],
                                             linewidth=2.0, marker='s', markersize=3, markevery=5,
                                             label="Reverse current")

                        elif (i_curr == 2):
                                y_diff = [0 for j in range(nb_ph)]
                                for j in range(nb_ph):
                                        for k in range(nb_sum):
                                                l = nb_ech - k - 1  + j * 2 * nb_ech
                                                y_diff[j] += self.y_data[index_acq_graph][l] - self.y_data[index_acq_graph][ l + nb_ech]
                                for j in range(nb_ph):
                                        y_diff[j]= y_diff[j]/nb_sum
                                        data_file = (f"{x[j]:.6f}") + self.COMMA + (f"{y_diff[j]:.6f}") # six decimals
                                        nbytes = file.write(data_file + self.NEW_LINE)   # write data from Arduino in the file + NL
                                file.flush()            # Don't forget to flush before closing the file
                                file.close
                                plt.plot(x, y_diff, color=self.gra_color[2],
                                         linewidth=2.5, marker='D', markersize=3, markevery=5,
                                         label="Difference current")
                                self.ax.plot(x, y_diff, color=self.gra_color[2],
                                             linewidth=2.5, marker='D', markersize=3, markevery=5,
                                             label="Difference current")

                flat_x_data = x
                flat_y_data = (y_diff + y_for + y_rev)
                plt.xlim(min(flat_x_data), max(flat_x_data))        # set x limits
                plt.ylim(min(flat_y_data), max(flat_y_data))        # set y limits

                self.ax.set_xlim(min(flat_x_data), max(flat_x_data))        # set x limits
                self.ax.set_ylim(min(flat_y_data), max(flat_y_data))

                if self.champ6.text()>self.champ7.text():
                    self.ax.set_title("Acquisition " + str(index_acq) +"\n" + "Cycles with a scan rate of " +  self.champ10.text() + " V/s \n Range["+ self.champ7.text()+ " V, " + self.champ6.text() + " V]", fontsize=14, fontweight='bold', pad=15)
                else  :
                    self.ax.set_title("Acquisition " + str(index_acq) +"\n" + "Cycles with a scan rate of " + self.champ10.text() + " V/s \n Range["+ self.champ6.text()+ " V, " + self.champ7.text() + " V]", fontsize=14, fontweight='bold', pad=15)

                self.ax.set_xlabel("E (V)", fontsize=12, fontweight='medium')

                if (str_unit == self.EMPTY or str_unit == "uA"):
                            str_unit = "µA"
                self.ax.set_ylabel("I (" + str_unit + ")", fontsize=12, fontweight='medium')
                self.ax.tick_params(axis='both', labelsize=10)

                self.ax.grid(True, linestyle='--', alpha=0.4, linewidth=0.8, color='#888888')
                self.ax.set_axisbelow(True)
                self.ax.legend(loc='best', framealpha=0.95, fontsize=10,
                               edgecolor='#cccccc', fancybox=True)
                # refresh canvas
                self.canvas.draw()


                plt.title("Acquisition " + str(index_acq_graph) +"\n" + "Equivalent scan rate of " + self.param[index_acq_graph][4] + " V/s \n Range["+ self.param[index_acq_graph][0]+ " V, " + self.param[index_acq_graph][1] + " V]")            # Title
                plt.xlabel("E (V)")             # x labels
                if (str_unit  == "uA"):
                            str_unit = "µA"
                plt.ylabel("I (" + str_unit + ")")            # y labels
                plt.legend()
                plt.show()          # Show graph on screen
        # end of function
        
                                        
        #********************************
        #* Entering the modem's number  *
        #********************************
        def principal(self):
            
            # on verifie si les champ obligatoire son rempli sinon on affiche un message d'erreur
             if self.champ6.text()!="" and self.champ7.text()!="" and self.champ8.text()!="" and self.champ9.text()!="" and self.champ10.text()!="" and self.champ11.text()!="":
              # on definie ici les vecteur d'acquisition pour qu'a chaque fois on execute la fonction on reinitialise les valeur
                self.x_data = [[] for i in range(self.MAX_ACQ)]
                self.y_data = [[] for i in range(self.MAX_ACQ)]
                                
                modem_number = self.champ.text()
                if (modem_number == self.EMPTY):
                        self.port_board = self.PORT_BOARD + "0"  # Default to /dev/ttyUSB0
                else:
                        modem_number = str(modem_number)
                        self.port_board = self.PORT_BOARD + modem_number
                       
                #********************************
                #* Openning of the serial link  *
                #********************************
                self.Arduino_Serial = serial.Serial(self.port_board, self.BAUD_RATE, timeout=self.TIME_OUT)
                time.sleep(self.DELAY_1s) #give the connection a second to settle
                msg="SquareWave"
                message = msg.encode(self.UTF_8)
                self.Arduino_Serial.write(message)
                time.sleep(self.DELAY_1s)      
                #****************************************
                #* Board detection  & set up constants  *
                #****************************************
                self.board_detection()
                self.set_contants()
                
                #********************************
                #* RTIA set-up & UNIT           *
                #********************************
                self.set_rtia()
                self.set_unit()
                        
                #********************************
                #* Printing of input message    *
                #********************************
                print ("Enter Parameters like 0.6,-0.2,5,50,21,20 then ACQ to start acquisition and TRA to graph the data \n")
                         
                #********************************
                #* Infinite loop                *
                #********************************
                i=0                
                while True:
                        if (index_acq == self.MAX_ACQ):            # setting WARNING message
                                for w in range(8):
                                        print(self.WARNING[w])
                                self.CMD_AVA = {self.CMD: self.CMD_CMD, self.PAR: self.CMD_PAR, self.TRA: self.CMD_TRA, self.DEF: self.EMPTY, self.MODE: self.CMD_MODE, self.EXIT: self.CMD_EXIT}
                 # au debut on envoit les donner à l'arduino puis ACQ puis TRA puis EXIT
                        if i==0 :
                                    received = self.champ6.text()+","+self.champ7.text()+","+self.champ8.text()+","+self.champ9.text()+","+self.champ10.text()+","+self.champ11.text()
                        elif i==1:
                                            received="ACQ"
                        elif i==2:
                                            received="TRA"
                        elif i==3:
                                            received="EXIT"
                        self.tst_cmd(received)
                        #accepts input puts it in variable 'received'
                        if ( self.cmd_code == self.SET and self.cmd_status == True): #in case you entered "1,-1.25,1.25,5"
                                #print ("You Entered :", received)   
                                self.params = [name.strip() for name in received.split(self.COMMA)]
                                self.set_param()
                                #print(Estart, Estop, eq_srate)                                                     
                                self.acq_time = abs((2*nb_ech * ((Estart - Estop)/(eq_srate * 2 * nb_ech)))) + delay_stab # add the delay to stabilize Estart
                                iacq_time = int(self.acq_time)
                                if (iacq_time > self.MINUTE):
                                        i_minute = iacq_time // self.MINUTE
                                        i_second = iacq_time % self.MINUTE
                                        print( "The acquisition will take roughly : ", i_minute, "minutes and",i_second,"seconds" )
                                else:
                                        print( "The acquisition will take roughly : ", (f"{self.acq_time:.2f}"), " seconds")
                                self.set_acq_value()
                                self.set_acq_size()
                                time.sleep(10*self.DELAY_01s)
                                self.CMD_AVA[self.ACQ] = self.CMD_ACQ
                                i=1
                #********************************
                #* "ACQ" is received            *
                #********************************
                        if (  self.cmd_code == self.ACQ and self.cmd_status == True):                                 #if input is "ACQ"
                                message = received.encode(self.UTF_8)
                                self.Arduino_Serial.write(message)                                                                    
                                print(self.ACQ_START)
                                self.set_up_file(self.index_file)
                                time.sleep(self.DELAY_01s)                
                                self.set_acq_size()
                                self.set_param()
                                self.get_acq()
                                time.sleep(self.DELAY_01s)                
                                print (self.ACQ_END)
                                i=2
                #end of first if loop
                     
                
                #********************************
                #* "TRA" is received            *
                #********************************
                        if (  self.cmd_code == self.TRA and self.cmd_status == True):                                 #if input is "TRA"                                                                    
                                #acq_graph = input( "Enter the acquisition's number to graph [0," + str(index_acq -1) +"] (Return => last acq) : ")
                                #acq_graph=self.champ4.text()
                                acq_graph=""
                                if (acq_graph == self.EMPTY):
                                        index_acq_graph = index_acq - 1
                                else:
                                        index_acq_graph = int(acq_graph)
                                print(self.TRA_START)
                                time.sleep(self.DELAY_01s)
                                self.plot_acq (index_acq_graph, nb_ph, nb_ech)
                                print(self.TRA_END)
                                i=3
                        #end of if statement              
                
                 
                #*******************************
                #* "RTIA" is received   *
                #*******************************
                        if (  self.cmd_code == self.RTIA and self.cmd_status == True):
                                self.set_rtia()
                        # end of if statement
                
                #*******************************
                #* "UNIT" is received           *
                #*******************************
                        if (  self.cmd_code == self.UNIT and self.cmd_status == True):
                                self.set_unit()
                        # end of if statement
                
                #*******************************
                #* "PAR" is received           *
                #*******************************
                        if (  self.cmd_code == self.PAR and self.cmd_status == True):
                                #print (index_param)
                                for i in range(self.MAX_ACQ):                       
                                        str_param = "Acq " + str(i) + " :" + self.param[i][0]
                                        if ( i > (index_param - 1)):
                                                str_param = self.UNDEFINED
                                                for j in range(self.NB_PARAM - 1):
                                                        str_param += self.COMMA + self.UNDEFINED
                                                print (str_param)
                                        else:
                                                for j in range(self.NB_PARAM - 1):
                                                        str_param += self.COMMA + self.param[i][j+1]
                                                print (str_param)
                                      
                #********************************
                #* "FILE" is received           *
                #********************************
                        if (  self.cmd_code == self.FILE and self.cmd_status == True ):
                                #str_file_index = input(" Enter a number for the starting of indexing file (Return => 0) : ")
                                str_file_index =self.champ5.text()
                                if (str_file_index == self.EMPTY):
                                        str_file_index = "0"
                                self.index_file = int(str_file_index)
                                self.set_up_file(self.index_file)
                                           
                # end of infinite loop
                
                #********************************
                #* "CMD" or "" is received      *
                #********************************
                        if ( self.cmd_code == self.CMD or  self.cmd_code == self.DEF) and self.cmd_status == True:
                                for key in self.CMD_AVA:
                                        if (key != self.EMPTY):
                                                print(key, self.CMD_AVA[key])
                
                #********************************
                #* "MODE" or "" is received      *
                #********************************
                        if ( self.cmd_code == self.MODE and self.cmd_status == True):
                                str_nb_sum = input(" Enter the number of summing samples (Return => 1) : ")
                                if (str_nb_sum == self.EMPTY):
                                       str_nb_sum = "1"
                                nb_sum = int(str_nb_sum)
                                           
                #********************************
                #* "EXIT" is received           *
                #********************************
                        if ( self.cmd_code == self.EXIT):
                                self.Arduino_Serial.close()
                                break


             else:
                                 #message d'erreur sur les champs obligatoir
                                 msg = QMessageBox()
                                 msg.setIcon(QMessageBox.Critical)
                                 msg.setText("Error")
                                 msg.setInformativeText('please enter at least the link port, the number of cycles, the start potential, the two insertion potentials, and the scan speed')
                                 msg.setWindowTitle("Error")  
                                 msg.setWindowTitle('Quit')

                                 msg.exec_()

