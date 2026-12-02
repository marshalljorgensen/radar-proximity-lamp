# Radar Proximity Lamp

A lamp for my ECEN 307 (EE Lab I) project at UNL, November 2026. A distance sensor on a servo sweeps back and forth like a radar, and the light turns on when something comes within range. An OLED shows the sweep and any detections. I wrote the software for this project.

## How it works

- A VL53L1X time-of-flight sensor on a servo sweeps across the room. Readings farther than the set range are ignored.
- When something is detected, the light fades on. It gets brighter the closer the object is, and it stays on for the hold time after the last detection, then fades off. The light is dimmed with 20 kHz PWM.
- Three potentiometers set the detection range (0.25 to 3.75 m), the hold time (0 to 120 s) and the sweep angle (0 to 180 degrees). When a knob is turned, the OLED shows the current settings for a few seconds.
- A three-position switch picks Off, On (light always on) or Auto (radar mode).
- `radar.py` draws the radar screen on the OLED.

## Hardware

Raspberry Pi Pico running MicroPython, VL53L1X sensor (I2C), hobby servo, SSD1306 128x64 OLED (I2C), three potentiometers, a three-position switch, and a PWM-controlled light driver.

## Running it

1. Flash MicroPython to the Pico.
2. Put these drivers in `lib/` on the Pico (they're not mine, so they aren't in this repo): `ssd1306.py` from micropython-lib, and a MicroPython VL53L1X driver.
3. Copy `src/main.py` and `src/radar.py` to the Pico and reset it.
