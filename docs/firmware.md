# Firmware

The source targets an **ATmega328P-AU** using the Arduino AVR pin mapping. The board has a 12 MHz crystal with divide-by-eight selected, giving a target CPU clock of **1.5 MHz**.

| Function | Source design |
| :--- | :--- |
| ADC input | A0 |
| Sampling interval | 250 Hz via Timer1 |
| Contact-loss signal | Arduino D3 |
| LED output | Arduino D8 / PB0 |
| Beat indication | 13 sampling ticks, approximately 52 ms |
| Detection | Adaptive slope-energy peak detector |
| Refractory interval | Approximately 300 ms |

The program checks for contact loss, allows settling, suppresses detection near ADC rails, and generates an LED pulse for accepted detections. It does not generate a free-running heart-rate animation.

## Build

```bash
arduino-cli compile --fqbn arduino:avr:pro:cpu=8MHzatmega328 --build-property build.f_cpu=1500000L firmware/ThumbECG
```

The saved build attempt using Arduino AVR core 1.8.6 was blocked by a Windows compiler-launch error. This repository therefore does not claim a successful AVR build, flash, or hardware timing check. The Python detector mirror is a separate simulation result.

Do not use a standard 16 MHz Uno binary for this clock configuration.

Programming voltage, clock/fuse configuration, cell power, and ISP connections need bench verification. Fuse changes and programming are not automated in this repository. See the full [engineering notes](engineering-notes.md).

