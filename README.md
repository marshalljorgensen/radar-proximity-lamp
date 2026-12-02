# Radar-Style Proximity Sweeping Lamp

A smart lamp that sweeps a distance sensor back and forth like a radar and turns the light on when something comes into range. A small OLED shows a live radar screen with the sweep and every detection.

Built for ECEN 307 (EE Lab I) at the University of Nebraska–Lincoln, November 2026. **My role on this project was the software;** the code in this repo is mine.

## Features

- **Continuous sweep:** a servo sweeps a VL53L1X time-of-flight distance sensor (I²C) across the scan area
- **Three potentiometers** (read on ADC pins) set:
  - sweep angle
  - how long the light stays on after the last detection
  - maximum detection range (anything farther is ignored)
- **Custom radar display** on an SSD1306 128×64 OLED showing the sweep line and detected objects

## Hardware

- Raspberry Pi Pico (MicroPython)
- VL53L1X time-of-flight distance sensor (I²C)
- Hobby servo (PWM)
- SSD1306 128×64 OLED (I²C)
- 3 potentiometers

## Files

```
src/main.py    Sensor sweep, potentiometer controls, light control
src/radar.py   Radar-screen rendering for the OLED
```

## Running it

1. Flash MicroPython onto the Pico.
2. Copy these third-party drivers into `lib/` on the Pico (not included in this repo):
   - `ssd1306.py`: MicroPython SSD1306 driver (micropython-lib)
   - `vl53l1x.py`: a MicroPython VL53L1X driver
3. Copy `src/main.py` and `src/radar.py` to the Pico and reset.
