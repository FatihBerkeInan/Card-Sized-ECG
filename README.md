<div align="center">

# THUMB / ECG
### A heartbeat indicator in the footprint of a credit card

Two thumb contacts · AD8232 signal conditioning · Arduino-compatible beat detection

[Design](#the-design) · [Simulation results](#simulation-results) · [Open the hardware](#explore-the-project) · [Firmware](docs/firmware.md) · [Engineering notes](docs/engineering-notes.md)

</div>

<p align="center"><img src="docs/figures/board-3d.png" alt="KiCad 3D rendering of the unpopulated thumb ECG PCB with two exposed contact pads" width="850"></p>

*An actual KiCad rendering of the unpopulated PCB. Components and the coin cell are not shown.*

## The idea

Can a small card make a heartbeat visible through a single blinking LED?

THUMB / ECG explores a compact two-electrode design: both thumbs contact the board, an analog front end conditions the differential signal, and a microcontroller looks for beat-related signal changes. The LED is intended to respond to detected beats rather than blink at a preset rate.

**Current stage:** revision B is a CAD and reduced-order simulation prototype. Physical hardware has not been tested, and the AVR firmware build remains unverified.

## The design

| Design choice | Revision B |
| :--- | :--- |
| Footprint | **85.60 × 53.98 mm** |
| Thumb contacts | Two exposed **22 × 20 mm** pads |
| Board construction | Two copper layers, **0.8 mm FR4** |
| Analog front end | **AD8232ACPZ** |
| Controller | **ATmega328P-AU**, Arduino AVR pin mapping |
| Power | One **3 V CR2016** primary cell |
| Intended indication | Short green LED pulse following a detected beat |
| Assembly thickness target | Approximately **2.6–3.0 mm**, not physically measured |

<table>
<tr><td width="55%" valign="top">

**Layout and component plan**

<img src="docs/figures/board-preview.png" alt="Annotated plan view of the ECG card, component locations, and two thumb pads" width="500">

</td><td width="45%" valign="top">

**The engineering questions**

- Can two dry contacts provide a usable signal?
- How should electrode offset and contact loss be handled?
- Can the signal chain fit within a thin, battery-powered card?
- How can beat detection avoid turning ordinary noise into an LED flash?

These questions guide the design and the next bench tests.

</td></tr>
</table>

## Signal path

```mermaid
flowchart LR
    A["Two thumb contacts"] --> B["Input protection and bias"]
    B --> C["AD8232 and analog filtering"]
    C --> D["ATmega328P beat detector and LED"]
```

The design uses two body contacts; the bias arrangement does not add a third electrode. The modeled analog chain provides approximately **385 V/V gain at 10 Hz** and a **0.49–41.37 Hz** passband relative to that reference gain.

[Detailed circuit and assembly notes](docs/engineering-notes.md) · [Schematic PDF](hardware/Schematic.pdf)

## Simulation results

The existing reduced-order ngspice tests cover seven selected synthetic ECG cases from **45 to 180 BPM**, including an inverted waveform, electrode DC offsets, and a reduced-supply/impedance-imbalance case.

| Applied rate | ECG peak scale | Special condition | Matched synthetic beats | Estimated rate |
| ---: | ---: | :--- | ---: | ---: |
| 45 BPM | 0.25 mV | Low-amplitude case | 15 / 15 | 45.05 BPM |
| 60 BPM | 1.00 mV | +300 mV electrode offset | 19 / 19 | 60.00 BPM |
| 90 BPM | 1.00 mV | −300 mV electrode offset | 29 / 29 | 89.82 BPM |
| 120 BPM | 1.00 mV | 2.7 V supply; unequal source impedances | 38 / 38 | 120.00 BPM |
| 180 BPM | 1.00 mV | Higher-rate case | 58 / 58 | 180.72 BPM |
| 75 BPM | 2.50 mV | Higher-amplitude case | 24 / 24 | 75.00 BPM |
| 80 BPM | 1.00 mV | Reversed polarity | 26 / 26 | 79.79 BPM |

**209 of 209 in-window synthetic beats were matched, with no extra detections in these selected cases.** This is a result from an original reduced-order analog model and a Python mirror of the detector, not measured accuracy from a physical device or clinical study.

<p align="center"><img src="docs/figures/rate-summary.svg" alt="Estimated minus applied heart rate for seven selected synthetic simulation cases" width="760"></p>

### From an analog waveform to an LED trigger

<p align="center"><img src="docs/figures/simulation-results.png" alt="Modeled frequency response, synthetic ECG signal at the ADC input, and heartbeat trigger markers" width="820"></p>

The plots show the modeled frequency response and a 60 BPM synthetic case after settling. Orange markers indicate the Python detector's trigger times.

A 5 mV input case clips and is documented as outside the intended small-signal envelope. The selected interference-only case produced zero triggers after settling. See [simulation methods and limitations](docs/simulation.md).

## Design checks and remaining work

| Check | Recorded status |
| :--- | :--- |
| Schematic electrical rules | 0 ERC violations |
| PCB design rules | 0 errors/warnings; 0 unconnected items |
| Schematic/PCB parity | 0 reported issues |
| Selected reduced-order simulation cases | Passed |
| AVR firmware compilation and flashing | **Not yet verified** |
| Physical ECG, contact detection, and battery operation | **Not yet tested** |

The saved KiCad reports are included under [verification](verification/). Passing CAD rules does not establish electrical safety or real-world signal quality.

## Explore the project

| Component | Files |
| :--- | :--- |
| [Editable KiCad project](hardware/ECG_Thumb_Card.kicad_pro) | Schematic, PCB, project-local symbols, and footprints |
| [Schematic](hardware/Schematic.pdf) | PDF drawing and [preview](docs/figures/schematic.png) |
| [Bill of materials](hardware/BOM.csv) | Component selections and assembly notes |
| [Fabrication exports](hardware/gerbers/) | Prototype Gerber and drill files |
| [Firmware source](firmware/ThumbECG/) | Sampling, contact-loss handling, beat detector, and LED logic |
| [Simulation source](simulation/simulate.py) | Synthetic ECG generation and reduced-order ngspice tests |
| [Machine-readable results](simulation/results.json) | Exact values used in the displayed summary |

Open `hardware/ECG_Thumb_Card.kicad_pro` in **KiCad 9 or newer**. Keep its local library files together with the project.

To regenerate the rate-summary figure from the saved results:

```bash
python -m pip install -r simulation/requirements.txt
python simulation/plot_summary.py
```

The full analog simulation additionally requires the ngspice shared library. See [running the simulations](docs/simulation.md).

## Next steps

Compile and bench-test the firmware, assemble a prototype, verify the clock and analog response with an ECG simulator, and investigate dry-contact quality, motion artifacts, contact-loss behavior, and supply disturbance.

Body-contact evaluation requires an appropriate electrical-safety review. The present board is an engineering prototype, not a diagnostic or certified patient-connected device.

## Project

Project direction and repository: **[Fatih B. Inan](https://github.com/FatihBerkeInan)** · [finan3@gatech.edu](mailto:finan3@gatech.edu)

[Source and reproduction notes](docs/reproducibility.md)

