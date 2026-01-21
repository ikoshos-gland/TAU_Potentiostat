# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

ESP32-S3 based potentiostat firmware for electrochemical measurements. Supports two measurement modes:
- **Cyclic Voltammetry (CV)** - default mode
- **Square Wave Voltammetry (SWV)**

## Build Commands

```bash
# Build the project
pio run

# Upload to device
pio run --target upload

# Monitor serial output (115200 baud)
pio device monitor

# Build and upload
pio run --target upload && pio device monitor

# Clean build
pio run --target clean
```

## Hardware Configuration

- **Target Board**: ESP32-S3-DevKitC-1 (ESP32-S3-N16R8: 16MB Flash, 8MB PSRAM)
- **DAC**: MCP4725 (12-bit, I2C address 0x60)
- **ADC**: ADS1115 (16-bit, I2C address 0x48)
- **I2C Pins**: SDA=GPIO21, SCL=GPIO22
- **Control Pins**: LED=GPIO48, Marker=GPIO4, Cell Control=GPIO5

## Architecture

Single-file firmware (`src/main.cpp`) with timer-driven acquisition:

1. **Serial Protocol**: Commands received via USB CDC at 115200 baud
   - Mode selection: `VoltaCyclique` (CV) or `SquareWave` (SWV)
   - `BOARD` - returns board identifier
   - `ACQ` - starts measurement acquisition
   - Parameters sent as comma-separated values before `ACQ`

2. **Timer System**: ESP32 hardware timer (1μs resolution) triggers ISRs that set acquisition state flags

3. **Data Flow**:
   - CV mode: `val[cycle][sample]` array stores voltage/current pairs
   - SWV mode: `cur[sample]` array stores current values
   - Data output via Serial.println() after acquisition completes

4. **ISR Functions** (IRAM_ATTR):
   - `ISR_State()` - CV mode, sets state flag
   - `ISR_State1()` - SWV mode, sets state flag and increments counter

## Serial Parameter Format

**Cyclic Voltammetry** (5 params): `cycles,vstart,vstop,vstop1,period`

**Square Wave Voltammetry** (6 params): `Estart,Estop,dE,Esw,period,samples`
