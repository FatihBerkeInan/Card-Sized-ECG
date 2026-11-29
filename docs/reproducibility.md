# Source and reproduction notes

This public presentation uses the delivered **revision B** thumb ECG card design. The Desktop and Downloads copies of the PCB, schematic, simulation source, and firmware matched byte-for-byte when selected.

## Visuals

- `board-preview.png`: existing annotated component-plan drawing.
- `board-3d.png`: a KiCad assembly rendering of the actual PCB with the installed standard component models and a project-local nominal CR2016 cell model; it is not a photograph of assembled hardware.
- `simulation-results.png`: existing reduced-order simulation figure.
- `rate-summary.svg`: a new plot of the saved JSON case results.
- `schematic.png` and schematic PDF: exported circuit drawing.

The 3D view includes the installed KiCad component models and a nominal 20 mm diameter, 1.6 mm thick CR2016 cell above an insulation envelope. Cell details and wire routing are illustrative assembly geometry, not supplier-qualified mechanical parts. The rendering does not establish assembled clearance, battery mounting, or a functioning prototype.

## Source edition

Editable hardware files, local symbols/footprints, firmware, simulation source, numerical summaries, and fabrication exports are included. The simulation runner's ngspice-directory selection has an environment-variable override; the circuit and detector equations are unchanged.

The source design and software were developed with AI assistance under Fatih B. Inan's project direction. Simulation and CAD outputs require independent bench confirmation.

## Saved checks

The saved KiCad 9.0.2 DRC/ERC reports are dated 2026-11-12. The summary reports zero violations, unconnected items, and schematic parity issues. Firmware compilation and physical hardware testing remain false in the supplied validation record.

## Component references

- [AD8232 product and documentation](https://www.analog.com/en/products/ad8232.html)
- [ATmega328P product documentation](https://www.microchip.com/en-us/product/ATmega328P)

No new analog-performance or human-subject measurements were added for the GitHub presentation.


## Reproduce the assembly render

With KiCad 9 and its standard 3D model library installed:

```bash
python docs/render_assembly.py
```

Set `KICAD9_3DMODEL_DIR` if the library is installed in a nonstandard location. The rendering script uses temporary configuration/cache folders so it can run without modifying the user's KiCad settings. The battery model is attached to the existing J1 footprint for visualization; pads, nets, tracks, component positions, and board outline are unchanged.
