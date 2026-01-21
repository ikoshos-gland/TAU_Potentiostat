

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

class Fenetre1(QWidget):
        def __init__(self):# declaration du constructeur
                #**************************
                # declaration des atribue *
                #**************************
                #################################################"
                #self.PORT_ARDUINO = "/dev/cu.usbmodem641"
                #self.PORT_TEENSY  = "/dev/cu.usbmodem6837991"
                #self.PORT_BOARD = "/dev/cu.usbmodem"         # for MAC CPU
                #self.PORT_BOARD = "COM"                     # for PC CPU
                self.PORT_BOARD="/dev/ttyACM"                # for linux (ESP32-S3)
                self.BAUD_RATE =  115200
                self.TIME_OUT = 30
                
                self.EMPTY    = ""
                self.BOARD    = "BOARD"
                #************************************************
                self.ACQ      = "ACQ"
                self.CMD_ACQ  ="  = Start Acquisition"
                #************************************************
                self.CMD      = "CMD"
                self.CMD_CMD  = "  = Print Commands available"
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
                self.EXIT     = "EXIT"
                self.CMD_EXIT = " = Exit the script "
                #************************************************
                
                self.CMD_KEY = {self.ACQ: self.CMD_ACQ, self.CMD: self.CMD_CMD, self.FILE: self.CMD_FILE, self.PAR: self.CMD_PAR, self.TRA: self.CMD_TRA, self.RTIA: self.CMD_RTIA, self.UNIT: self.CMD_UNIT, self.DEF: self.EMPTY, self.EXIT: self.CMD_EXIT}
                self.CMD_AVA = {self.ACQ: self.CMD_ACQ, self.CMD: self.CMD_CMD, self.FILE: self.CMD_FILE, self.PAR: self.CMD_PAR, self.TRA: self.CMD_TRA, self.RTIA: self.CMD_RTIA, self.UNIT: self.CMD_UNIT, self.DEF: self.EMPTY, self.EXIT: self.CMD_EXIT}
                self.CMD_AVA.pop(self.ACQ) # Command ACQ not available at start up
                self.CMD_AVA.pop(self.TRA) # Command TRA not available at start up
                #print(CMD_AVA)
                
                
                self.BOARD_DETECTED = " board detected on "
                self.ESP32    = "ESP32-S3"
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
                self.MAX_CYCLE   = 3
                self.NB_PARAM    = 5
                self.acq_time=""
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

                self.R10k         = 10000.0
                self.RTIA_ESP32   =  1000000.0                # 1MΩ TIA feedback resistor (R6)
                self.KOHM         =  1000.0
                self.CODE_MAX_RTIA = 255
                self.CODE_MIN_RTIA =  12
                
                self.COEFF_mA     =          1000.0             # scale in mA
                self.COEFF_microA =       1000000.0             # scale in microA
                self.COEFF_nA     =    1000000000.0             # scale in nA
                self.COEFF_pA     = 1000000000000.0             # scale in pA
                
                #***********************
                #* File name to modify *
                #***********************
                self.FILE_NAME_ESP32   = "test"
                self.FILE_EXTENT = ".txt"
                self.READ_MODE  = "r"
                self.WRITE_MODE = "w"
                self.UTF_8      = "utf-8"
                
                #****************************
                #* Array for data from file 
                #****************************
                self.x = []
                self.y = []
                self.x_data = [[[] for j in range(self.MAX_CYCLE)] for i in range(self.MAX_ACQ)]
                self.y_data = [[[] for j in range(self.MAX_CYCLE)] for i in range(self.MAX_ACQ)]
                     
                #****************************
                #* Array cycle and colors 
                #****************************        
                self.nb_mes_cycle = [0,0,0,0]
                self.nb_acq_cycle = [0,0,0,0]
                self.gra_color = ['#2563eb', '#dc2626', '#16a34a']  # Blue, Red, Green
                
                #****************************
                #* Array for PARAMETERS     *
                #****************************
                self.params = [self.UNDEFINED,self.UNDEFINED,self.UNDEFINED,self.UNDEFINED,self.UNDEFINED]
                self.param  = [[self.UNDEFINED,self.UNDEFINED,self.UNDEFINED,self.UNDEFINED,self.UNDEFINED] for  i in range(self.MAX_ACQ)]   # maximum 16 sets of parameters
                self.rtia_val=""
                self.port_board=""
                self.cmd_code = ""
                self.nb_cycle=0
                self.index_file=0
                self.index_acq=0
                self.str_unit=""
                self.fichier=""
                self.liaison=True
                
                ##########################################################"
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
                        color: #2563eb;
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
                        border: 2px solid #2563eb;
                    }
                    QPushButton#startButton {
                        padding: 12px 30px;
                        border: none;
                        border-radius: 6px;
                        font-size: 14px;
                        font-weight: bold;
                        background-color: #2563eb;
                        color: white;
                    }
                    QPushButton#startButton:hover {
                        background-color: #1d4ed8;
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
                        background-color: #2563eb;
                        color: white;
                        padding: 5px;
                        font-weight: bold;
                    }
                    QMenuBar::item {
                        background-color: transparent;
                        padding: 5px 10px;
                    }
                    QMenuBar::item:selected {
                        background-color: #1d4ed8;
                    }
                    QMenu {
                        background-color: white;
                        border: 1px solid #e0e0e0;
                    }
                    QMenu::item:selected {
                        background-color: #2563eb;
                        color: white;
                    }
                """)

                # Create input fields
                self.champ = QLineEdit()
                self.champ.setPlaceholderText("0 for /dev/ttyACM0")

                self.champ2 = QLineEdit()
                self.champ2.setPlaceholderText("Default: 1000")

                self.champ3 = QLineEdit()
                self.champ3.setPlaceholderText("Default: uA")

                self.champ5 = QLineEdit()
                self.champ5.setPlaceholderText("Default: test")

                self.champ6 = QLineEdit()
                self.champ6.setPlaceholderText("1-3")

                self.champ7 = QLineEdit()
                self.champ7.setPlaceholderText("e.g., -0.5")

                self.champ8 = QLineEdit()
                self.champ8.setPlaceholderText("e.g., 0.5")

                self.champ9 = QLineEdit()
                self.champ9.setPlaceholderText("e.g., -0.5")

                self.champ10 = QLineEdit()
                self.champ10.setPlaceholderText("e.g., 0.1")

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
                titleLabel = QLabel("Cyclic Voltammetry")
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

                # CV Parameters Group
                cvGroup = QGroupBox("CV Parameters")
                cvLayout = QFormLayout()
                cvLayout.setSpacing(8)
                cvLayout.addRow("Number of Cycles:", self.champ6)
                cvLayout.addRow("Start Potential (V):", self.champ7)
                cvLayout.addRow("First Inversion (V):", self.champ8)
                cvLayout.addRow("Second Inversion (V):", self.champ9)
                cvLayout.addRow("Scan Speed (V/s):", self.champ10)
                cvGroup.setLayout(cvLayout)
                paramsLayout.addWidget(cvGroup)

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
                self.setWindowTitle("Cyclic Voltammetry - Potentiostat")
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
                    if (self.champ.text()!="" and self.champ6.text()!="" and self.champ7.text()!="" and self.champ8.text()!="" and self.champ9.text()!="" ):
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
            global  board, index_param
            ctrl_while = True
            # on entre dans la boucle on envoi un message Board et on lire les information de l'arduino si on reçoit
            # "ESP32" c'est a dire le nom de la carte on sort de la boucle
            while (ctrl_while):
                    message = self.BOARD.encode(self.UTF_8)
                    self.Arduino_Serial.write(message)
                    received = self.Arduino_Serial.readline()[:-2]  # reads line from ESP32 and strips out NL + CR
                    received_utf8 = received.decode(self.UTF_8)
                    print (received_utf8)
                    if (received_utf8 == self.ESP32):
                            ctrl_while = False      # to break the loop
                            board =  received_utf8
                            print (self.NEW_LINE + board + self.BOARD_DETECTED + self.QUOTE + self.port_board + self.QUOTE + self.NEW_LINE)
                            self.index_acq   = 0
                            index_param = 0


        #end of board detection function

        #*********************************
        #* Function to set up constants  *
        #*********************************
        def set_contants(self,board):
                global quant_DAC, offset_DAC, quant_ADC, offset_ADC,coeff_conv,conv_period, rtia, delay_stab, gain
                quant_DAC   = self.QUANT_DAC_ESP32
                offset_DAC  = self.OFFSET_DAC_ESP32
                quant_ADC   = self.QUANT_ADC_ESP32
                offset_ADC  = self.OFFSET_ADC_ESP32
                coeff_conv  = self.COEFF_CONV_ESP32
                conv_period = self.CONV_PERIOD_ESP32
                rtia = self.RTIA_ESP32
                delay_stab  = self.DELAY_STAB_ESP32
                gain = -1.0
        #end of set_constants function
                        
        #*********************************
        #* Function to set up RTIA       *
        #*********************************

        def set_rtia(self,board):

                str_rtia = self.champ2.text()
                #si on entre la valeur de la resistance on la stock quand rtia_val sinon on stock la valeur par default
                if (str_rtia == self.EMPTY):
                        self.rtia_val = self.RTIA_ESP32
                else:
                        self.rtia_val = float(str_rtia) * self.KOHM
        #end of set_rtia function
        
        #*********************************
        #* Function to set up UNIT       *
        #********************************* 
        def set_unit(self,board):
                global  c_unit
                self.str_unit = self.champ3.text()
                #si on entre la l'unité du courant on la stock quand c_unit sinon on stock la valeur par default
                if (self.str_unit == self.EMPTY or self.str_unit == "uA"):
                        c_unit = self.COEFF_microA
                elif (self.str_unit == "mA"):
                        c_unit = self.COEFF_mA
                elif (self.str_unit == "nA"):
                        c_unit = self.COEFF_nA
                elif (self.str_unit == "pA"):
                        c_unit = self.COEFF_pA
        #end of set_unit function
                        
        #****************************************
        #* Function test the command received   *
        #****************************************
        def tst_cmd(self,received):
                global cmd_code, cmd_status
                # on cherche si l'argument est dans le contenaire CMD_AVA puis es qu'il est dans CMD_KEY et on lui donne la valeur approprier au cmd_stuts et cmd_code sinon on ecrit un message d'erreur
                if (received not in self.CMD_AVA):
                        if (received in self.CMD_KEY):
                                print ("Command not available")
                                cmd_status = False
                        else:
                                cmd_code = self.SET
                                cmd_status = True
                else:
                        cmd_code = received
                        cmd_status = True
        #end of tst_cmd function
                        
        #****************************************
        #* Function to set up acquisition size  *
        #****************************************
        def set_acq_size(self,board):
                        global  nb_acq_tot
                        # ESP32 calculation (same as Teensy)
                        nb_acq_half_cycle =  code_vstart - code_vstop
                        nb_acq_half_cycle1 =  abs(code_vstop1 - code_vstop)
                        nb_acq_half_cycle2 =  abs(code_vstop1 - code_vstart)
                        if ( nb_acq_half_cycle < 0):
                                nb_acq_half_cycle = - nb_acq_half_cycle
                        if (self.nb_cycle == 1):
                                self.nb_acq_cycle[0] = (nb_acq_half_cycle2+nb_acq_half_cycle1 + nb_acq_half_cycle) + 1
                                nb_acq_tot = self.nb_acq_cycle[0]
                        if (self.nb_cycle == 2):
                                self.nb_acq_cycle[0] = (nb_acq_half_cycle2+nb_acq_half_cycle1 + nb_acq_half_cycle)
                                self.nb_acq_cycle[1] = self.nb_acq_cycle[0] + 1
                                nb_acq_tot = self.nb_acq_cycle[0] + self.nb_acq_cycle[1]
                        if (self.nb_cycle == 3):
                                self.nb_acq_cycle[0] = (nb_acq_half_cycle2+nb_acq_half_cycle1 + nb_acq_half_cycle)
                                self.nb_acq_cycle[1] = self.nb_acq_cycle[0]
                                self.nb_acq_cycle[2] = self.nb_acq_cycle[0] + 1
                                nb_acq_tot = self.nb_acq_cycle[0] + self.nb_acq_cycle[1] + self.nb_acq_cycle[2]

                        print (nb_acq_tot, self.nb_acq_cycle[0], self.nb_acq_cycle[1], self.nb_acq_cycle[2])

        #end of set_acq_size function
                                        
        #***************************************
        #* Function to set up ACQ values       *
        #***************************************
        def set_acq_value(self,board):
                global code_vstart, code_vstop,code_vstop1
                # ESP32 calculation
                period = round(conv_period * quant_DAC/srate)           # compute the period according to srate
                str_vstart = str(int(round( vstart/(quant_DAC * gain) + offset_DAC)))   # compute the DAC code for Vstart
                str_vstop  = str(int(round(  vstop/(quant_DAC * gain) + offset_DAC)))   # compute the DAC code for Vstop
                str_vstop1  = str(int(round(  vstop1/(quant_DAC * gain) + offset_DAC)))   # compute the DAC code for Vstop
                str_period = str(period)
                transmit = str_cycle + self.COMMA + str_vstart + self.COMMA + str_vstop + self.COMMA+ str_vstop1 + self.COMMA + str_period
                message = transmit.encode(self.UTF_8)
                self.Arduino_Serial.write(message)
                print ("You Transmitted :", transmit)
                #print ("Acquisition number/cycle :", 2*(int(str_vstart) - int(str_vstop) + 1))
                self.nb_cycle    = int(str_cycle)
                code_vstart = int(str_vstart)
                code_vstop  = int(str_vstop)
                code_vstop1  = int(str_vstop1)
        #end of set_acq_value function
                                        
        #************************************
        #* Function to set up file          *
        #************************************
        def set_up_file(self,board):
                global file_name, file
                file_name = self.FILE_NAME_ESP32
                self.sauvegarde=self.fichier
                self.fichier=self.champ5.text()
                self.index_file +=1
                if self.fichier == self.EMPTY :     
                    file_name = "test" + str(self.index_file ) + self.FILE_EXTENT 
                    file = open( file_name, self.WRITE_MODE,encoding = self.UTF_8)   # create a new file
                    print(file_name)
                else:
                    if self.fichier==self.sauvegarde:
                        file_name = self.fichier + str(self.index_file ) + self.FILE_EXTENT 
                        file = open( file_name, self.WRITE_MODE,encoding = self.UTF_8)   # create a new file
                        print(file_name)
                    else:
                        self.index_file=0
                        file_name = self.fichier + self.FILE_EXTENT 
                        file = open( self.fichier+self.FILE_EXTENT, self.WRITE_MODE,encoding = self.UTF_8)   # create a new file
                        print(file_name)
                time.sleep(self.DELAY_01s)
                
        #end of set_up_file function 
        
        #************************************
        #* Function to handle acquisition   *
        #************************************ 
        def get_acq(self):
                
                
                global  index_param
                i_acq = 0
                ctrl_while = True
                time.sleep(self.acq_time - 1) # to avoid a long time out for the serial link
        
                while (ctrl_while):
                        data = self.Arduino_Serial.readline()[:-2]  # reads line from Arduino and stips out NL + CR
                        data_utf8 = data.decode(self.UTF_8)
                        if ( data_utf8 != "" ):                          
                                line = data_utf8.split(self.COMMA)
                                print (i_acq,",",nb_acq_tot,",",data_utf8)
                              
                                if ( i_acq >= 0 and i_acq < self.nb_acq_cycle[0]):
                                        i_cycle = 0
                                if ( i_acq >= self.nb_acq_cycle[0] and i_acq < nb_acq_tot ):
                                        i_cycle = 1
                                if ( i_acq >= (self.nb_acq_cycle[0] + self.nb_acq_cycle[1]) and i_acq < nb_acq_tot ):
                                        i_cycle = 2
                                #print(index_acq, i_cycle)
                                val_v = (int(line[0]) - offset_DAC) * gain * quant_DAC
                                val_c = (int(line[1]) - offset_ADC) * quant_ADC * coeff_conv * (c_unit/self.rtia_val) # select COEFF_mA or COEFF_microA
                                self.x_data[self.index_acq][i_cycle].append(val_v)                                                
                                self.y_data[self.index_acq][i_cycle].append(val_c)
                                
                                
                                data_file = (f"{val_v:.6f}") + self.COMMA + (f"{val_c:.6f}") # six decimals
                                nbytes = file.write(data_file + self.NEW_LINE)   # write data from Arduino in the file + NL 
                                i_acq = i_acq + 1

                                
                                if (i_acq == nb_acq_tot):
                                        ctrl_while = False
                index_param += 1
                self.index_acq   += 1
                file.flush()            # Don't forget to flush before closing the file
                file.close
                self.CMD_AVA[self.TRA] = self.CMD_TRA
                self.Arduino_Serial.close()
                #print(CMD_AVA)
        #end of get_acq function
                
        #****************************************
        #* Function to set acquisition limits   *
        #****************************************
        def set_acq_limits(self,params):
                global f_cycle, str_cycle, vstart, vstop, srate , vstop1
                for i in range(self.NB_PARAM) :
                        if (i == 0 ):
                            if (params[i] != self.EMPTY):
                                 self.param[self.index_acq][0] = params[0]
                            else:
                                params[0] = self.param[self.index_acq - 1][0]
                                self.param[self.index_acq][0] = params[0]
                            f_cycle = float(params[0])
                            str_cycle  = params[0]
         
                        elif (i == 1) :
                            if (params[i] != self.EMPTY):
                                self.param[self.index_acq][1] = params[1]
                            else:
                                params[1] = self.param[self.index_acq - 1][1]
                                self.param[self.index_acq][1] = params[1]
                            vstart  = float(params[1])
                        
                        elif (i == 2) :
                            if (params[i] != self.EMPTY):
                                self.param[self.index_acq][2] = params[2]
                            else:
                                params[2] = self.param[self.index_acq - 1][2]
                                self.param[self.index_acq][2] = params[2]
                            vstop   = float(params[2])
                        elif (i == 3) :
                            if (params[i] != self.EMPTY):
                                self.param[self.index_acq][3] = params[3]
                            else:
                                params[3] = self.param[self.index_acq - 1][3]
                                self.param[self.index_acq][3] = params[3]
                            vstop1   = float(params[3])        # extracts the srate value in V/s
                                                          
                            
                        elif (i == 4) :
                            if (params[i] != self.EMPTY):
                                self.param[self.index_acq][4] = params[4]
                            else:
                                params[4] = self.param[self.index_acq - 1][4]
                                self.param[self.index_acq][4] = params[4]
                            srate   = float(params[4])        # extracts the srate value in V/s
                                                                                    
        #print(param[index_acq])
                                                           
        #********************************
        #* Function to plot cycle       *
        #********************************
        def plot_cycle (self,index_acq):
                self.ax.clear()
                # Modern axis styling
                self.ax.spines['top'].set_visible(False)
                self.ax.spines['right'].set_visible(False)
                self.ax.spines['left'].set_linewidth(1.2)
                self.ax.spines['bottom'].set_linewidth(1.2)
                self.ax.set_facecolor('#ffffff')

                for i_cycle in range(self.nb_cycle):
                        self.x = self.x_data[index_acq][i_cycle]
                        self.y = self.y_data[index_acq][ i_cycle]
                        self.ax.plot(self.x, self.y, color=self.gra_color[i_cycle],
                                     linewidth=2.0, marker='o', markersize=3, markevery=10,
                                     label="Cycle " + str(i_cycle + 1))
                self.flat_x_data = [item for sublist in self.x_data[index_acq] for item in sublist]
                self.flat_y_data = [item for sublist in self.y_data[index_acq] for item in sublist]

                self.ax.set_xlim(min(self.flat_x_data), max(self.flat_x_data))        # set x limits
                self.ax.set_ylim(min(self.flat_y_data), max(self.flat_y_data))        # set y limits

                if self.champ8.text()>self.champ9.text():
                    self.ax.set_title("Acquisition " + str(self.index_acq) +"\n" + "Cycles with a scan rate of " + self.champ10.text() + " V/s \n Range["+ self.champ9.text()+ " V, " + self.champ8.text() + " V]", fontsize=14, fontweight='bold', pad=15)
                else  :
                    self.ax.set_title("Acquisition " + str(self.index_acq) +"\n" + "Cycles with a scan rate of " + self.champ10.text() + " V/s \n Range["+ self.champ8.text()+ " V, " + self.champ9.text() + " V]", fontsize=14, fontweight='bold', pad=15)

                self.ax.set_xlabel("Potential (V)", fontsize=12, fontweight='medium')
                if (self.str_unit == self.EMPTY or self.str_unit == "uA"):
                            self.str_unit = "µA"
                self.ax.set_ylabel("Current (" + self.str_unit + ")", fontsize=12, fontweight='medium')
                self.ax.tick_params(axis='both', labelsize=10)

                self.ax.grid(True, linestyle='--', alpha=0.4, linewidth=0.8, color='#888888')
                self.ax.set_axisbelow(True)
                self.ax.legend(loc='best', framealpha=0.95, fontsize=10,
                               edgecolor='#cccccc', fancybox=True)
                # refresh canvas
                self.canvas.draw()
                
              
                
                
                
                                      
        def principal(self):
                # on verifie si les champ obligatoire son rempli sinon on affiche un message d'erreur
                if self.champ6.text()!="" and self.champ7.text()!="" and self.champ8.text()!="" and self.champ9.text()!="" and self.champ10.text()!="":
                        # on verifie que le nombre de cycle et entre 1 et 3 si c'est le cas on verifi la valeur min et max des potentiel son correcte
                         if float(self.champ6.text())>3 or float(self.champ6.text())<=0 :   
                             # message d'erreur sur le nombre de cycle
                             msg = QMessageBox()
                             msg.setIcon(QMessageBox.Critical)
                             msg.setText("Error")
                             msg.setInformativeText('Max number of cycles equal to 3')
                             msg.setWindowTitle("Error")
                             msg.setWindowTitle('Quit')

                             msg.exec_()
                         elif (float(self.champ7.text())>2.5 or float(self.champ7.text())<=-2.5) or (float(self.champ8.text())>2.5 or float(self.champ8.text())<=-2.5) or (float(self.champ9.text())>2.5 or float(self.champ9.text())<=-2.5) :
                             # message d'erreur la valeur du potentiel min et max
                             msg = QMessageBox()
                             msg.setIcon(QMessageBox.Critical)
                             msg.setText("Error")
                             msg.setInformativeText('the current supplied by the card is between -2.5 and 2.5')
                             msg.setWindowTitle("Error")
                             msg.setWindowTitle('Quit')

                             msg.exec_()
                         else:
                            # on verifie si les potentiel son correctement initaliser     
                             if (float(self.champ7.text())<=float(self.champ8.text()) and float(self.champ9.text())<=float(self.champ8.text()) and float(self.champ9.text())<=float(self.champ7.text())) or (float(self.champ7.text())>=float(self.champ8.text()) and float(self.champ9.text())>=float(self.champ8.text()) and float(self.champ9.text())>=float(self.champ7.text())):
                                 # on definie ici les vecteur d'acquisition pour qu'a chaque fois on execute la fonction on reinitialise les valeur
                                self.x_data = [[[] for j in range(self.MAX_CYCLE)] for i in range(self.MAX_ACQ)]
                                self.y_data = [[[] for j in range(self.MAX_CYCLE)] for i in range(self.MAX_ACQ)]
                                
                                #********************************
                                #* Entering the modem's number  *
                                #********************************
                                
                                modem_number = self.champ.text()
                                if (modem_number == self.EMPTY):
                                        self.port_board = self.PORT_BOARD + "0"  # Default to /dev/ttyUSB0
                                else:
                                        modem_number = str(modem_number)
                                        self.port_board = self.PORT_BOARD + modem_number
                                        self.liason=False
                                       
                                #********************************
                                #* Openning of the serial link  *
                                #********************************
                                self.Arduino_Serial = serial.Serial(self.port_board, self.BAUD_RATE, timeout=self.TIME_OUT)
                                time.sleep(self.DELAY_1s) #give the connection a second to settle
                                msg="VoltaCyclique"
                                message = msg.encode(self.UTF_8)
                                self.Arduino_Serial.write(message)
                                time.sleep(self.DELAY_1s)      
                                #****************************************
                                #* Board detection  & set up constants  *
                                #****************************************
                                self.board_detection()
                                self.set_contants(board)
                                
                                #********************************
                                #* RTIA set-up & UNIT           *
                                #********************************
                                self.set_rtia(board)
                                self.set_unit(board)
                                        
                                #********************************
                                #* Printing of input message    *
                                #********************************
                                print ("Enter Parameters like 2,-1.25,1.25,0.5 then ACQ to start acquisition and TRA to graph the data \n")
                                i=0       
                                #********************************
                                #* Infinite loop                *
                                #********************************                
                                while True:
                                        if (self.index_acq == self.MAX_ACQ):            # setting WARNING message
                                                for w in range(8):
                                                        print(self.WARNING[w])
                                                self.CMD_AVA = {self.CMD: self.CMD_CMD, self.PAR: self.CMD_PAR, self.TRA: self.CMD_TRA, self.DEF: self.EMPTY, self.EXIT: self.CMD_EXIT}
                                        
                                        
                                        # au debut on envoit les donner à l'arduino puis ACQ puis TRA puis EXIT
                                        if i==0 :
                                                received = self.champ6.text()+","+self.champ7.text()+","+self.champ8.text()+","+self.champ9.text()+","+self.champ10.text()
                                        elif i==1:
                                            received="ACQ"
                                        elif i==2:
                                            received="TRA"
                                        elif i==3:
                                            received="EXIT"
                                        self.tst_cmd(received)
                                        #accepts input puts it in variable 'received'
                                        if (cmd_code == self.SET and cmd_status == True): #in case you entered "1,-1.25,1.25,5"
                                                #print ("You Entered :", received)   
                                                self.params = [name.strip() for name in received.split(self.COMMA)]
                                                self.set_acq_limits(self.params)
                                                #print(f_cycle, vstart, vstop, srate)                                                     
                                                self.acq_time = (2.0 * f_cycle * abs(vstart - vstop)/srate) + delay_stab # add the delay to stabilize vstart
                                                print( "The acquisition will take roughly : ", (f"{self.acq_time:.2f}"), " seconds")              
                                                self.set_acq_value(board)
                                                time.sleep(10*self.DELAY_01s)
                                                self.CMD_AVA[self.ACQ] = self.CMD_ACQ
                                                i=1 # pour passer à l'acquesition
                                #********************************
                                #* "ACQ" is received            *
                                #********************************
                                        if ( cmd_code == self.ACQ and cmd_status == True):                                 #if input is "ACQ"
                                                message = received.encode(self.UTF_8)
                                                self.Arduino_Serial.write(message)                                                                    
                                                print(self.ACQ_START)
                                                self.set_up_file(board)
                                                time.sleep(self.DELAY_01s)                
                                                self.set_acq_size(board)
                                                self.set_acq_limits(self.params)
                                                self.get_acq()
                                                print (self.ACQ_END)
                                                i=2  # pour passer au tracer
                                #end of first if loop
                                     
                                
                                #********************************
                                #* "TRA" is received            *
                                #********************************
                                        if ( cmd_code == self.TRA and cmd_status == True):                                 #if input is "TRA"                                                                    
                                                #acq_graph = input( "Enter the acquisition's number to graph [0," + str(index_acq -1) +"] (Return => last acq) : ")
                                                #acq_graph=self.champ4.text()
                                                acq_graph=""
                                                if (acq_graph == self.EMPTY):
                                                        index_acq_graph = self.index_acq - 1
                                                else:
                                                        index_acq_graph = int(acq_graph)
                                                
                                                print(self.TRA_START)
                                                time.sleep(self.DELAY_01s)
                                                self.plot_cycle (index_acq_graph)
                                                print(self.TRA_END)
                                                i=3  # pour sortir de la boucle
                                        #end of if statement              
                                
                                 
                                #*******************************
                                #* "RTIA" is received           *
                                #*******************************
                                        if ( cmd_code == self.RTIA and cmd_status == True):
                                                self.set_rtia(board)
                                        # end of if statement
                                
                                #*******************************
                                #* "UNIT" is received           *
                                #*******************************
                                        if ( cmd_code == self.UNIT and cmd_status == True):
                                                self.set_unit(board)
                                        # end of if statement
                                
                                #*******************************
                                #* "PAR" is received           *
                                #*******************************
                                        if ( cmd_code == self.PAR and cmd_status == True):
                                                #print (index_param)
                                                for i in range(self.MAX_ACQ):                       
                                                        str_param = "Acq " + str(i) + " :" + self.param[i][0]
                                                        if ( i > (index_param - 1)):
                                                                str_param = self.UNDEFINED
                                                                for j in range(3):
                                                                        str_param += self.COMMA + self.UNDEFINED
                                                                print (str_param)
                                                        else:
                                                                for j in range(3):
                                                                        str_param += self.COMMA + self.param[i][j+1]
                                                                print (str_param)
                                                      
                                #********************************
                                #* "FILE" is received           *
                                #********************************
                                        if ( cmd_code == self.FILE and cmd_status == True ):
                                                str_file_index =self.champ5.text()
                                                if (str_file_index == self.EMPTY):
                                                        str_file_index = "0"
                                                self.index_file = int(str_file_index)
                                                self.set_up_file(board)
                                                           
                                # end of infinite loop
                                
                                #********************************
                                #* "CMD" or "" is received      *
                                #********************************
                                        if (cmd_code == self.CMD or cmd_code == self.DEF) and cmd_status == True:
                                                for key in self.CMD_AVA:
                                                        if (key != self.EMPTY):
                                                                print(key, self.CMD_AVA[key])
                                                                
                                #********************************
                                #* "EXIT" is received           *
                                #********************************
                                        if (cmd_code == self.EXIT):
                                                self.Arduino_Serial.close()
                                                break
                             else:
                                 # message d'erreur sur les potentiels
                                 msg = QMessageBox()
                                 msg.setIcon(QMessageBox.Critical)
                                 msg.setText("Error")
                                 msg.setInformativeText('Incorrect potential input')
                                 msg.setWindowTitle("Error")
                                 msg.setWindowTitle('Quit')

                                 msg.exec_()
                else:
                                #message d'erreur sur les champs obligatoire
                                 msg = QMessageBox()
                                 msg.setIcon(QMessageBox.Critical)
                                 msg.setText("Error")
                                 msg.setInformativeText('please enter at least the link port, the number of cycles, the start potential, the two insertion potentials, and the scan speed')
                                 msg.setWindowTitle("Error")      
                                 msg.setWindowTitle('Quit')

                                 msg.exec_()
