# PLL Loop Filter & Noise Analysis Tool

A command-line Python tool for analog PLL loop filter design and noise/NTF evaluation. It computes compensated loop filter components for a second-order PLL, estimates thermal noise contribution, and plots the noise transfer function (NTF) plus power spectral density (PSD).

## Features

- Compute loop filter components: `C1`, `C2`, `R2`
- Validate input parameters and use reasonable defaults
- Convert analog PLL parameters to design quantities
- Estimate thermal resistor noise using `4 k_B T R`
- Evaluate and plot the NTF magnitude
- Plot PSD from `Vnoise^2 * |NTF(ω)|^2`
- Save plots to `ntf_plot.png`

## Input Parameters

- `Phase margin (°)` — PLL phase margin in degrees. Controls loop stability and transient response.
- `Charge pump current (Icp)` in `μA` — charge pump bias current used in loop gain.
- `Loop bandwidth (ωp)` in `rad/s` — PLL loop bandwidth in angular frequency.
- `KVCO` in `MHz/V` — VCO gain, converted internally to `rad/s/V`.
- `Dividing ratio (N)` — feedback divider ratio used in the PLL.
- `Temperature (K)` — thermal noise temperature in Kelvin.

## Output

The script prints a formatted table of computed loop filter components:

- `C1` in `pF`
- `C2` in `pF`
- `R2` in `kΩ`

It also prints a thermal noise estimate `Vnoise` in `V/√Hz` and generates a figure containing:

- NTF magnitude versus frequency
- PSD in `dB V²/Hz` versus frequency

## Mathematical Overview

This tool implements a standard second-order PLL loop filter design. Key relationships:

- `T1` and `T2` are derived from the loop bandwidth and phase margin.
- `C1`, `C2`, and `R2` are computed to satisfy the loop filter transfer function.
- `Vnoise = sqrt(4 k_B T R)` models thermal resistor noise.
- `NTF(ω) = (Kvco / (jω)) / (1 + L(jω))`, where `L(jω)` is the open-loop gain.
- `PSD(ω) = Vnoise^2 * |NTF(ω)|^2`.

## How to Run

1. Open a terminal in the project folder.
2. Run:

```bash
python main.py
```

3. Enter or accept the default values when prompted.
4. Review the printed component table and the generated plot.

## Example Run

```
Phase margin (°) [60.0]: 65
Charge pump current (Icp) in uA [50.0]: 60
Loop bandwidth (ωp) in rad/s [100000.0]: 120000
KVCO (MHz/V) [100.0]: 150
Dividing ratio (N) [100]: 200
Temperature (K) [300]: 300
```

The script will print the calculated `C1`, `C2`, `R2`, and thermal noise, then save the combined NTF/PSD plot as `ntf_plot.png`.

## Units Notes

- `Phase margin` is in degrees.
- `Loop bandwidth` is entered in `rad/s` and used directly in design equations.
- `KVCO` is entered in `MHz/V`; the script converts it to `rad/s/V` using `1e6 * 2π`.
- Output capacitances are shown in `pF` and resistance in `kΩ`.
- Frequency plots are shown in `Hz` even though calculations use `ω = 2π f`.

## Output Plot Description

The saved plot `ntf_plot.png` contains two vertically stacked panels:

1. `NTF Magnitude` — the noise transfer function magnitude in dB versus frequency.
2. `NTF Power Spectral Density` — the corresponding PSD, showing how thermal noise is shaped by the PLL.
