# Source and reproduction notes

This public presentation uses the delivered **revision B** thumb ECG card design. The Desktop and Downloads copies of the PCB, schematic, simulation source, and firmware matched byte-for-byte when selected.

## Visuals

- `board-preview.png`: existing annotated component-plan drawing.
- `board-3d.png`: a new KiCad rendering of the actual unpopulated PCB; it is not a photograph of assembled hardware.
- `simulation-results.png`: existing reduced-order simulation figure.
- `rate-summary.svg`: a new plot of the saved JSON case results.
- `schematic.png` and schematic PDF: exported circuit drawing.

The 3D view deliberately shows the bare PCB. It does not establish component height, assembly clearance, or a functioning prototype.

## Source edition

Editable hardware files, local symbols/footprints, firmware, simulation source, numerical summaries, and fabrication exports are included. The simulation runner's ngspice-directory selection has an environment-variable override; the circuit and detector equations are unchanged.

The source design and software were developed with AI assistance under Fatih B. Inan's project direction. Simulation and CAD outputs require independent bench confirmation.

## Saved checks

The saved KiCad 9.0.2 DRC/ERC reports are dated 2026-11-12. The summary reports zero violations, unconnected items, and schematic parity issues. Firmware compilation and physical hardware testing remain false in the supplied validation record.

## Component references

- [AD8232 product and documentation](https://www.analog.com/en/products/ad8232.html)
- [ATmega328P product documentation](https://www.microchip.com/en-us/product/ATmega328P)

No new analog-performance or human-subject measurements were added for the GitHub presentation.

