#!/usr/bin/env python3
"""
Simple test script to verify ESP32-S3 potentiostat firmware
"""
import serial
import time
import sys

# Configuration
PORT = "/dev/ttyACM0"  # ESP32-S3 USB port
BAUD_RATE = 115200
TIMEOUT = 5

def test_connection():
    print(f"Opening serial port {PORT} at {BAUD_RATE} baud...")

    try:
        # Open serial with DTR/RTS disabled to prevent reset loop
        ser = serial.Serial()
        ser.port = PORT
        ser.baudrate = BAUD_RATE
        ser.timeout = TIMEOUT
        ser.dtr = False  # Disable DTR to prevent reset
        ser.rts = False  # Disable RTS to prevent reset
        ser.open()

        print("Waiting for ESP32-S3 to stabilize...")
        time.sleep(4)  # Wait for boot messages to complete

        # Clear any boot messages
        ser.reset_input_buffer()
        time.sleep(0.5)

        # Read any startup messages first
        print("\n--- Startup Messages ---")
        while ser.in_waiting:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line:
                print(f"  {line}")

        # Test 1: Send BOARD command
        print("\n--- Test 1: BOARD Command ---")
        ser.write(b"BOARD")
        time.sleep(1)

        response = ""
        while ser.in_waiting:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line:
                print(f"Response: '{line}'")
                if "ESP32" in line:
                    response = line

        if response == "ESP32-S3":
            print("\nSUCCESS: Board detected correctly!")
        elif response:
            print(f"\nBoard responded: {response}")
        else:
            print("\nNo valid response received")

        ser.close()
        print("\nTest complete!")
        return True

    except serial.SerialException as e:
        print(f"ERROR: Could not open serial port: {e}")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_connection()
