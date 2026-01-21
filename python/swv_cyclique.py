# -*- coding: utf-8 -*-
"""
Created on Tue Jun 15 10:52:44 2021

@author: anis
"""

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


from volta import Fenetre1

from swv import Fenetre

#**********************************************************
#* Global variables for method selection
#**********************************************************
received = ""
var = ""

#**********************************************************
#* declaratoin de la class qui herite de la class Qwidget *
#**********************************************************


class Fenetre2(QWidget):

    def __init__(self):
        #PORT_BOARD = "/dev/cu.usbmodem"         # for MAC CPU
        #self.PORT_BOARD = "COM"                     # for PC CPU
        self.PORT_BOARD="/dev/ttyACM"                # for linux (ESP32-S3)
        self.BAUD_RATE =  115200
        self.TIME_OUT = 30
        self.DELAY_1s  = 1


        QWidget.__init__(self) # initialisation du qwidget

        # Set window style
        self.setStyleSheet("""
            QWidget {
                background-color: #f8f9fa;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QLabel {
                color: #333333;
                font-size: 13px;
            }
            QLabel#title {
                font-size: 20px;
                font-weight: bold;
                color: #2563eb;
                padding: 10px;
            }
            QLabel#subtitle {
                font-size: 12px;
                color: #666666;
                padding-bottom: 15px;
            }
            QLineEdit {
                padding: 10px;
                border: 2px solid #e0e0e0;
                border-radius: 6px;
                background-color: white;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 2px solid #2563eb;
            }
            QPushButton {
                padding: 12px 30px;
                border: none;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton#cvButton {
                background-color: #2563eb;
                color: white;
            }
            QPushButton#cvButton:hover {
                background-color: #1d4ed8;
            }
            QPushButton#swvButton {
                background-color: #16a34a;
                color: white;
            }
            QPushButton#swvButton:hover {
                background-color: #15803d;
            }
            QGroupBox {
                font-size: 13px;
                font-weight: bold;
                color: #333333;
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: white;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 5px;
            }
        """)

        # Main layout
        mainLayout = QVBoxLayout()
        mainLayout.setContentsMargins(30, 25, 30, 25)
        mainLayout.setSpacing(15)

        # Title
        titleLabel = QLabel("Potentiostat Control")
        titleLabel.setObjectName("title")
        titleLabel.setAlignment(Qt.AlignCenter)
        mainLayout.addWidget(titleLabel)

        # Subtitle
        subtitleLabel = QLabel("ESP32-S3 Electrochemical Measurement System")
        subtitleLabel.setObjectName("subtitle")
        subtitleLabel.setAlignment(Qt.AlignCenter)
        mainLayout.addWidget(subtitleLabel)

        # Port input group
        portGroup = QGroupBox("Connection Settings")
        portLayout = QVBoxLayout()
        portLayout.setContentsMargins(15, 20, 15, 15)

        portLabel = QLabel("Serial Port Number:")
        portLabel.setStyleSheet("font-weight: bold; margin-bottom: 5px;")
        self.champ = QLineEdit()
        self.champ.setPlaceholderText("e.g., 0 for /dev/ttyACM0")
        self.champ.setMinimumHeight(40)

        portLayout.addWidget(portLabel)
        portLayout.addWidget(self.champ)
        portGroup.setLayout(portLayout)
        mainLayout.addWidget(portGroup)

        # Method selection group
        methodGroup = QGroupBox("Select Measurement Method")
        methodLayout = QVBoxLayout()
        methodLayout.setContentsMargins(15, 20, 15, 15)
        methodLayout.setSpacing(12)

        # Button layout
        buttonLayout = QHBoxLayout()
        buttonLayout.setSpacing(15)

        self.cvButton = QPushButton("Cyclic Voltammetry")
        self.cvButton.setObjectName("cvButton")
        self.cvButton.setMinimumHeight(50)
        self.cvButton.setMinimumWidth(200)
        self.cvButton.clicked.connect(lambda: self.selectMethod("VoltaCyclique"))

        self.swvButton = QPushButton("Square Wave")
        self.swvButton.setObjectName("swvButton")
        self.swvButton.setMinimumHeight(50)
        self.swvButton.setMinimumWidth(200)
        self.swvButton.clicked.connect(lambda: self.selectMethod("SquareWave"))

        buttonLayout.addWidget(self.cvButton)
        buttonLayout.addWidget(self.swvButton)
        methodLayout.addLayout(buttonLayout)
        methodGroup.setLayout(methodLayout)
        mainLayout.addWidget(methodGroup)

        # Add stretch at bottom
        mainLayout.addStretch()

        self.setLayout(mainLayout)
        self.resize(520, 360)
        self.setWindowTitle('Potentiostat - Method Selection')

        # Center window on screen
        self.center()

    def center(self):
        qr = self.frameGeometry()
        cp = QDesktopWidget().availableGeometry().center()
        qr.moveCenter(cp)
        self.move(qr.topLeft())

    def selectMethod(self, method):
        global received, var
        var = self.champ.text()

        if var != "":
            try:
                self.port_board = self.PORT_BOARD + var
                self.Arduino_Serial = serial.Serial(self.port_board, self.BAUD_RATE, timeout=self.TIME_OUT)
                received = method
                self.Arduino_Serial.close()
                self.close()
            except Exception as e:
                msg = QMessageBox()
                msg.setIcon(QMessageBox.Critical)
                msg.setText("Connection Error")
                msg.setInformativeText(f"Could not connect to {self.PORT_BOARD}{var}\n\n{str(e)}")
                msg.setWindowTitle("Error")
                msg.exec_()
        else:
            msg = QMessageBox()
            msg.setIcon(QMessageBox.Warning)
            msg.setText("Port Required")
            msg.setInformativeText("Please enter the serial port number.\n\nExample: Enter '0' for /dev/ttyACM0")
            msg.setWindowTitle("Input Required")
            msg.exec_()


# Main execution
if __name__ == "__main__":
    app = QApplication.instance()
    if not app:
        app = QApplication(sys.argv)

    fen2 = Fenetre2()
    fen2.show()
    app.exec_()

    time.sleep(1)

    if received == "SquareWave":
        app = QApplication.instance()
        if not app:
            app = QApplication(sys.argv)
        fen1 = Fenetre()
        fen1.show()
        app.exec_()
    elif received == "VoltaCyclique":
        app = QApplication.instance()
        if not app:
            app = QApplication(sys.argv)
        fen = Fenetre1()
        fen.show()
        app.exec_()
