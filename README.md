# HF SSB Radio Transmitter Design (6–9 MHz, 30 W, J3E)

Engineering design calculations and **Micro-Cap / SPICE** simulations of the output RF chain for a shortwave single-sideband (SSB, class `J3E`) radio transmitter per **GOST 22579-86**.

## Key Technical Specifications

| Parameter | Value |
| :--- | :--- |
| **Frequency Band** | `6.0 – 9.0 MHz` (`f_mid = 7.5 MHz`) |
| **Modulation / Class** | SSB (`J3E`), suppressed carrier, audio bandwidth `300–3400 Hz` |
| **Output Power at Antenna** | `P_a = 30 W` peak (Type 1 radio station, GOST 22579-86) |
| **Antenna Impedance** | `Z_a = 1700 − j60 Ω` @ 6 MHz · `1700 + j60 Ω` @ 9 MHz |
| **Coaxial Feeder** | `RK 50-4-11` (`50 Ω`, length `6.75 m`, `η_f = 95.0%` @ 9 MHz, VSWR match `≥ 0.95`) |
| **Antenna Matching Network (AMN)** | L/LC-network (`Q_L = 100`), `η = 94.41%` across 6.0 / 7.5 / 9.0 MHz |
| **Harmonic Suppression LPF** | 9th-order Chebyshev (`f_p = 9.2 MHz`, `A_p = 0.1 dB`, `Q = 100`) |
| **RF Power Amplifier** | `IRF520` MOSFET (`E_0 = 32 V`, `P_out = 42 W`, `P_0 = 57.54 W`, `η = 72.99%`, `R_eq1 = 10.53 Ω`) |

## Block Diagram & Key Simulation Results

![Structural Block Diagram](docs/figures/struct_scheme.png)

### End-to-End RF Output Chain Schematic (`9 MHz`)
![Full Output Tract Schematic](docs/figures/full_tract_shema.png)

| RF PA Output Waveforms (`IRF520`) | 9th-Order Chebyshev LPF Frequency Response |
| :---: | :---: |
| ![OUM Waveforms](docs/figures/oum_waveforms.png) | ![LPF AC Response](docs/figures/lpf_AC.png) |

### Output Spectrum at Antenna Load
![Full Tract Antenna Spectrum](docs/figures/full_tract_spec_ant.png)

## Repository Structure

```text
rf-transmitter-9mhz-spice/
├── spice/
│   ├── 01_oum_irf520.cir       # IRF520 RF power amplifier stage
│   ├── 02_lpf_cheb9.cir        # 9th-order Chebyshev harmonic LPF
│   ├── 03_ant_eq.cir           # Equivalent antenna load model (6–9 MHz)
│   ├── 04_ansu_9MHz.cir        # Antenna matching network at 9 MHz
│   ├── 05_feeder_9MHz.cir      # Lossy 50 Ω coaxial feeder model
│   └── 06_full_tract_9MHz.cir  # Integrated output chain (PA -> LPF -> Feeder -> AMN -> Antenna)
├── scripts/
│   └── calc_transmitter.py     # Cross-check calculation script for all RF stages
└── docs/
    ├── design_calculations.md  # Detailed stage-by-stage engineering calculations
    └── figures/                # SPICE schematics, AC/Z sweeps, waveforms, and spectra
```

## Quick Start

Run the analytical cross-check script:

```bash
python3 scripts/calc_transmitter.py
```

Open any `.cir` netlist in `spice/` with **Micro-Cap 12** (or adapt directives for Ngspice/LTspice) to reproduce DC, AC, impedance, and transient harmonic simulations.
