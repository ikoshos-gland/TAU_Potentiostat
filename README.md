# TAU Potentiostat

<p align="center">
  <img src="https://img.shields.io/badge/Platform-ESP32--S3-blue?style=for-the-badge&logo=espressif" alt="ESP32-S3"/>
  <img src="https://img.shields.io/badge/GUI-PyQt5-green?style=for-the-badge&logo=qt" alt="PyQt5"/>
  <img src="https://img.shields.io/badge/IDE-PlatformIO-orange?style=for-the-badge&logo=platformio" alt="PlatformIO"/>
</p>

An open-source, low-cost potentiostat based on **ESP32-S3** microcontroller for electrochemical measurements. Features a modern Python GUI for real-time data visualization and supports both **Cyclic Voltammetry (CV)** and **Square Wave Voltammetry (SWV)** measurement modes.

---

## Features

- **Dual Measurement Modes**
  - Cyclic Voltammetry (CV) - Up to 3 cycles
  - Square Wave Voltammetry (SWV)

- **High-Resolution Hardware**
  - 12-bit DAC (MCP4725) for precise voltage control
  - 16-bit ADC (ADS1115) for accurate current measurement
  - Voltage range: ±2.5V

- **Modern GUI**
  - Professional PyQt5 interface
  - Real-time data plotting with matplotlib
  - Export data to text files
  - Save plots as images (PNG/JPEG)

- **Affordable & Accessible**
  - Total hardware cost under $30
  - Open-source firmware and software
  - Easy to build and modify

---

## Hardware Requirements

| Component | Model | Description |
|-----------|-------|-------------|
| Microcontroller | ESP32-S3-DevKitC-1 | ESP32-S3-N16R8 (16MB Flash, 8MB PSRAM) |
| DAC | MCP4725 | 12-bit I2C DAC (Address: 0x60) |
| ADC | ADS1115 | 16-bit I2C ADC (Address: 0x48) |
| TIA Resistor | 1MΩ | Transimpedance amplifier feedback |

### Pin Configuration

| Function | GPIO Pin |
|----------|----------|
| I2C SDA | GPIO 21 |
| I2C SCL | GPIO 22 |
| LED Indicator | GPIO 48 |
| Marker Output | GPIO 4 |
| Cell Control | GPIO 5 |

### Circuit Diagram

```
                    ┌─────────────┐
                    │   ESP32-S3  │
                    │             │
    ┌───────────────┤ GPIO21(SDA) │
    │   ┌───────────┤ GPIO22(SCL) │
    │   │           └─────────────┘
    │   │
┌───┴───┴───┐       ┌─────────────┐
│  MCP4725  │       │   ADS1115   │
│   (DAC)   │       │    (ADC)    │
└─────┬─────┘       └──────┬──────┘
      │                    │
      │    ┌─────────┐     │
      └────┤ EC Cell ├─────┘
           └─────────┘
```

---

## Software Requirements

### Firmware
- [PlatformIO](https://platformio.org/) IDE
- ESP32 Arduino Framework

### Python GUI
- Python 3.8+
- PyQt5
- matplotlib
- numpy
- pyserial

---

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/ikoshos-gland/TAU_Potentiostat.git
cd TAU_Potentiostat
```

### 2. Upload Firmware to ESP32-S3

```bash
# Build the firmware
pio run

# Upload to device
pio run --target upload

# Monitor serial output (optional)
pio device monitor
```

### 3. Install Python Dependencies

```bash
cd python
pip install -r requirements.txt
```

Or install manually:

```bash
pip install PyQt5 matplotlib numpy pyserial
```

---

## Usage

### Starting the Application

```bash
cd python
python3 swv_cyclique.py
```

### Step-by-Step Guide

1. **Connect Hardware**
   - Connect ESP32-S3 to your computer via USB
   - Ensure the potentiostat circuit is properly connected

2. **Select Method**
   - Enter the serial port number (e.g., `0` for `/dev/ttyACM0`)
   - Click either **Cyclic Voltammetry** or **Square Wave** button

3. **Configure Parameters**

   **For Cyclic Voltammetry:**
   | Parameter | Description | Range |
   |-----------|-------------|-------|
   | Number of Cycles | Scan cycles | 1-3 |
   | Start Potential | Initial voltage | ±2.5V |
   | First Inversion | Upper/lower vertex | ±2.5V |
   | Second Inversion | Return vertex | ±2.5V |
   | Scan Speed | Voltage sweep rate | V/s |

   **For Square Wave Voltammetry:**
   | Parameter | Description | Example |
   |-----------|-------------|---------|
   | Start Potential | Initial voltage | 0.6V |
   | Final Potential | End voltage | -0.2V |
   | Increment | Step size | 5mV |
   | Pulse Height | Square wave amplitude | 50mV |
   | Scan Speed | Equivalent scan rate | 0.021 V/s |
   | Avg. Points | Samples to average | 20 |

4. **Start Acquisition**
   - Click **Start Acquisition** button
   - Wait for measurement to complete
   - View results in the plot area

5. **Save Results**
   - Use **File → Save Plot** to save the graph
   - Data is automatically saved to a text file

---

## Project Structure

```
TAU_Potentiostat/
├── src/
│   └── main.cpp              # ESP32-S3 firmware
├── python/
│   ├── swv_cyclique.py       # Main launcher (method selector)
│   ├── volta.py              # Cyclic Voltammetry GUI
│   ├── swv.py                # Square Wave Voltammetry GUI
│   ├── test_esp32.py         # Hardware test script
│   └── requirements.txt      # Python dependencies
├── include/                  # Header files (if needed)
├── lib/                      # External libraries
├── test/                     # Test files
├── platformio.ini            # PlatformIO configuration
├── CLAUDE.md                 # Development notes
└── README.md                 # This file
```

---

## Serial Protocol

The ESP32-S3 firmware communicates via USB CDC at **115200 baud**.

### Commands

| Command | Description |
|---------|-------------|
| `BOARD` | Returns board identifier ("ESP32-S3") |
| `VoltaCyclique` | Set mode to Cyclic Voltammetry |
| `SquareWave` | Set mode to Square Wave Voltammetry |
| `ACQ` | Start data acquisition |

### Parameter Format

**Cyclic Voltammetry:** `cycles,vstart,vstop,vstop1,period`

**Square Wave Voltammetry:** `Estart,Estop,dE,Esw,period,samples`

---

## Data Output Format

Data is saved as comma-separated values (CSV):

```
voltage,current
-0.500000,0.000123
-0.499000,0.000125
...
```

---

## Troubleshooting

### Common Issues

| Problem | Solution |
|---------|----------|
| Port not found | Check USB connection, try different port number |
| No response from board | Reset ESP32-S3, re-upload firmware |
| Plot not updating | Ensure acquisition completed successfully |
| Permission denied (Linux) | Add user to dialout group: `sudo usermod -a -G dialout $USER` |

### Linux Serial Port Permissions

```bash
# Add user to dialout group
sudo usermod -a -G dialout $USER

# Log out and log back in for changes to take effect
```

---

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## Authors

- **TAU Research Group**

---

## Acknowledgments

- Adafruit for MCP4725 and ADS1115 libraries
- ESP32 Arduino community
- PyQt5 and matplotlib developers

---

## References

1. Bard, A. J., & Faulkner, L. R. (2001). *Electrochemical Methods: Fundamentals and Applications*. Wiley.
2. Wang, J. (2006). *Analytical Electrochemistry*. Wiley-VCH.

---

<p align="center">
  Made with ❤️ for electrochemistry research
</p>
