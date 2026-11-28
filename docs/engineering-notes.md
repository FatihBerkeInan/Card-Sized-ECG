# THUMB / ECG, revision B

Open hardware/ECG_Thumb_Card.kicad_pro in KiCad 9 or newer. This is an engineering prototype for bench evaluation, not a verified human-use or diagnostic product.

## What is included

- Editable KiCad schematic and fully connected two-layer PCB, project-local symbols and contact/programming footprints.
- BOM, drill/Gerber files for a prototype board, position file, plan-view preview, schematic PDF.
- Original reduced-order ngspice model, reproducible simulation script, synthetic waveforms and results.
- Arduino source for the ATmega328P, not an assembled Arduino module. No firmware binary is supplied.

## Physical design

| Item | Selection |
| --- | --- |
| Card dimensions | 85.60 x 53.98 mm, rounded corners |
| PCB | 0.8 mm FR4, two copper layers, all components on front |
| ECG front end | AD8232ACPZ, 4 x 4 mm LFCSP with grounded exposed pad |
| Thumb electrodes | Two exposed 22 x 20 mm copper pads, no paste, ENIG prototype finish |
| Controller | ATmega328P-AU, TQFP-32, Arduino AVR core |
| Clock | ABM8-12.000MHZ-B2-T, divided by 8 for 1.5 MHz CPU |
| Heartbeat LED | LTST-C190KGKT 0603 green LED, 4.7k series resistor |
| Cell | One 3V CR2016, 20 mm diameter, 1.6 mm thick, primary/nonrechargeable |
| Estimated maximum assembly thickness | About 2.6-3.0 mm including PCB, cell insulation and adhesive; mechanical target, not a measured assembly |

The battery lands accept insulated wire leads. Obtain a supplier-welded lead assembly around a CR2016 cell, for example Renata CR2016 MFR. This is a procurement item to confirm, not a claim that a bare coin cell has solderable wires. Do not solder directly to the cell and do not recharge it. No tall holder, USB connector, charging circuit or Arduino development board is used.

The rear plane and routing stay away from the electrode areas to limit parasitic capacitance. Gold contact plating is a prototype choice. Durability and dry-skin signal quality require testing; stainless contacts can be evaluated in a later revision.

## Signal chain

Each thumb passes through two matched 180k resistors, a low-leakage BAV199 clamp pair, and the AD8232 input. Each input returns to the RLD bias through 10M. AC leads-off mode is selected; LOD+ goes to Arduino D3. The AD8232 RLD amplifier is compensated by 1nF and does not drive a third body electrode.

The first-order high-pass nominal corner is 0.482 Hz (10M, 3.3uF, and the AD8232 gain-of-100 feedback architecture). The Sallen-Key filter uses 649k / 649k / 3.9nF / 10nF, with op-amp gain 4.01 from 301k / 100k. Nominal f0 is 39.3 Hz, Q about 0.756, and total unloaded gain 401. The modeled gain at 10 Hz is 385.3 V/V after the specified input loading.

The filtered output drives A0 through 1k with a 100nF ADC reservoir. Both MCU VCC pins, all grounds, AVCC, AREF bypass and RESET pull-up are connected. The LED cathode is grounded; Arduino D8/PB0 drives its anode through 4.7k. A flash is triggered by a detected ECG beat; there is no programmed BPM oscillator.

## Tests completed before PCB generation

ngspice 44 ran the passive input network, equivalent AD8232 DC-cancellation stage, finite-gain op amp, real low-pass topology, ADC RC and rail limiting. This is an ORIGINAL REDUCED-ORDER MODEL, NOT the manufacturer's AD8232 macro model. It cannot prove the fabricated circuit will work.

| Applied rate (BPM) | ECG peak scale (mV) | Electrode DC offset (V) | Matched beats | Measured rate (BPM) |
| --- | --- | --- | --- | --- |
| 45 | 0.25 | +0.0 | 15/15 | 45.05 |
| 60 | 1.00 | +0.3 | 19/19 | 60.00 |
| 90 | 1.00 | -0.3 | 29/29 | 89.82 |
| 120 | 1.00 | +0.0 | 38/38 | 120.00 |
| 180 | 1.00 | +0.0 | 58/58 | 180.72 |
| 75 | 2.50 | +0.0 | 24/24 | 75.00 |
| 80 | 1.00 | +0.0 | 26/26 | 79.79 |

All 209 in-window synthetic beats were matched, with no extra detections in those cases. The 120 BPM case uses a 2.7V model supply and 100k/500k skin impedance imbalance. The 80 BPM waveform has reversed polarity. Those are selected cases, not a clinical accuracy study or full cross-product sweep.

- Modeled passband: 0.49 to 41.37 Hz relative to 10 Hz gain.
- A 20uV, 60Hz differential interference-only stimulus produced zero heartbeat triggers after settling.
- A 5mV waveform clips. This is explicitly outside the intended amplitude envelope; firmware suppresses detection near ADC rails.
- The analytical 10,000-draw passive tolerance check found all tested denominator coefficients positive. See Tolerance_analysis.json.
- Final ERC: zero violations. Final DRC: zero errors/warnings, zero unconnected items. Schematic/PCB parity: zero issues.

The test deliberately assumes a quiet stationary synthetic ECG and a controlled input common mode. It does NOT verify AD8232 AC contact detection, fast restore, internal noise, RLD loop stability, strong mains pickup, electrode motion, ESD, battery impedance, firmware execution timing or real thumbs. In particular, the 2.7V analog-model case does not prove operation at the MCU brownout threshold.

## Firmware and programming

The source samples A0 at 250 Hz using Timer1: 1.5MHz / 8 / 750. The ADC clock is 93.75kHz. A slope-energy detector with an adaptive peak threshold detects either polarity, waits for settling, and enforces a 300ms refractory period. Each accepted beat produces a 52ms green flash. Contact loss holds the LED off and resets the detector. Motion can still create false beats.

Build with Arduino AVR core 1.8.6 or a compatible version, the Pro Mini ATmega328P pin mapping, and build.f_cpu=1500000L. Do not use an Uno 16MHz binary. The supplied compile.bat invokes arduino-cli. The installed AVR compiler failed to launch with Windows Illegal System DLL Relocation, so this source has NOT been compiled, flashed or measured. The detector was tested by a Python mirror, not by execution of this C++ binary.

Program through temporary 3V ISP pogo contacts. Standard J2 pin order: 1 MISO, 2 VCC, 3 SCK, 4 MOSI, 5 RESET, 6 GND. Verify actual tool voltage before connecting; use a slow ISP clock, initially about 125kHz. Do not connect programmer power and the cell simultaneously unless the programmer is explicitly configured for target-voltage sensing without driving VCC.

Fuse target after confirming the fitted crystal: LFUSE 0x7F (12MHz crystal /8), HFUSE 0xD9 (ISP enabled, no bootloader start), EFUSE 0xFD (2.7V brownout). Fuse changes are intentionally not automated. Measure the sampling clock and confirm crystal start-up at the intended loaded cell voltage. Brownout tolerance can stop operation above nominal 2.7V; replace the cell before its loaded voltage falls below about 2.9V.

## Assembly notes

- Prototype fabrication: 0.8mm board, ENIG, 0.15mm tracks, 0.127mm clearance, 0.50/0.25mm vias. Confirm these dimensions with the chosen fab.
- Keep the thumb pads free of solder paste. Other circuit copper is solder-mask covered. Inspect for solder bridges around AD8232 and the ATmega.
- Use 0.1% input resistors R1-R4. Other resistors can be 1%; match R8/R9 if midpoint accuracy is important.
- C6/C7 and crystal capacitors: C0G, 5% or better. C2: C0G. C1: low-leakage 3.3uF X7R, effective capacitance checked. Supply/bypass capacitors: X7R/X5R, at least 6.3V, effective capacitance checked at bias.
- Crystal loading starts with 27pF per side for an 18pF load plus estimated stray capacitance. Tune or reduce capacitance if required by measured start-up margin; parasitics are not known from software alone.
- Affix the insulated cell entirely within its drawing envelope. Route welded leads to J1 with strain relief and correct polarity. Check assembled height. Never place bare cell metal on exposed signal lands.

## Required bench sequence

1. Keep human contacts unused. Check polarity, shorts, IC orientation and exposed-pad soldering. Compile firmware successfully before flashing.
2. Initially power from a current-limited isolated bench supply at 3.0V. Measure current; a design estimate is roughly 0.7-1.5mA with short LED pulses, not a verified battery-life figure. Investigate current above a few mA.
3. Check TP1 supply, TP7 analog supply (typically a little lower because of R20), TP5 midpoint near half the analog rail, and TP4 output near that midpoint with a differential simulator attached.
4. Feed a calibrated ECG simulator through representative source impedances. Test 45, 60, 120 and 180 BPM; verify flash count, sample rate, both signal polarities and ADC rail inhibition. Check missedTicks in a debugger or instrumented bench build.
5. Sweep electrode offset, contact impedance and 50/60Hz common-mode interference. Verify LOD+ changes with one/both inputs open, and that LED activity stops on disconnection. If it does not, revise the contact detection before proceeding.
6. Verify RLD-loop stability and settling on a scope, cell-loaded voltage, start-up, LED-induced supply disturbance and maximum current. Confirm external wiring and protection independently.
7. Before any body-contact evaluation, obtain an appropriate electrical-safety review. Use battery power only with ALL USB, programmers, scopes, bench supplies, chargers and other external leads removed. This board is not a certified patient isolation system.

## Sources and reproducibility

- AD8232 data sheet, Rev D, including two-electrode biasing, AC leads-off and filter topology: https://www.analog.com/media/en/technical-documentation/data-sheets/ad8232.pdf
- ATmega328P documentation: https://www.microchip.com/en-us/product/ATmega328P
- Crystal: https://www.mouser.com/en/ProductDetail/ABRACON/ABM8-12.000MHZ-B2-T
- Renata cell dimensions: https://www.renata.com/en/products/lithium-batteries/

simulation/simulate.py uses Python, NumPy, Matplotlib and the ngspice shared library supplied with KiCad. It currently locates ngspice in the usual Windows KiCad 9 installation. Delete case_*.npz to force regeneration of the analog simulations; cached cases otherwise allow detector-only iteration. The standalone .cir files can also be loaded in a compatible ngspice simulator. These are not vendor device models.
