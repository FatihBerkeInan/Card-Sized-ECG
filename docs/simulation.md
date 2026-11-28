# Simulation methods and reproduction

## What was modeled

The original reduced-order ngspice model includes input loading, an equivalent high-pass/DC-cancellation stage, a finite-gain op amp, the external low-pass network, ADC-input filtering, and output rail limiting.

It is **not Analog Devices' AD8232 macro model**. The model does not reproduce all internal silicon behavior. The beat detector is evaluated through its Python mirror, rather than compiled AVR execution.

The two displayed plots have different sources:

- `simulation-results.png`: the existing analog simulation export.
- `rate-summary.svg`: regenerated from the seven cases in `simulation/results.json`, without fitting or changing their values.

## Replot the saved cases

```bash
python -m pip install -r simulation/requirements.txt
python simulation/plot_summary.py
```

## Full model run

The supplied runner uses the Windows ngspice shared library distributed with KiCad 9. Its default directory is `C:\Program Files\KiCad\9.0\bin`. Set `KICAD_NGSPICE_DIR` if the library is installed elsewhere.

```powershell
python simulation/simulate.py
```

The script generates synthetic stimuli, runs the analog model, applies the Python detector, and writes result files locally. It can cache `case_*.npz` simulation output. Cached outputs are not part of this source edition; running from a clean checkout regenerates them.

The standalone [frequency-response deck](../simulation/frequency_response.cir) is also included.

## Interpretation

All 209 in-window beats matched in seven selected cases. These are not a full combination sweep over amplitudes, offsets, impedances, rates, or noise levels. The analysis assumes a stationary synthetic ECG and controlled common mode.

A 5 mV case clips. The reduced 2.7 V analog-supply case does not prove microcontroller operation at its brownout threshold.

Not established here: real-thumb signal quality, motion rejection, AC leads-off behavior, RLD-loop stability, ESD performance, silicon noise, firmware timing, or battery life.

The saved analytical tolerance summary uses 10,000 passive-component draws. It is not a silicon Monte Carlo or a measured stability result.

