# Leaky Integrator as Short-Term Memory (Neuro-B7)

[![CI](https://github.com/hitmanguy/leaky-integrator-stm-circuit/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/hitmanguy/leaky-integrator-stm-circuit/actions/workflows/ci.yml)
![LTspice](https://img.shields.io/badge/LTspice-Verified%20Schematics-0067B8)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.svg)

An analog neuromorphic circuit study (**Neuro-B7: Brain-Inspired Circuits**) modeling **biological short-term memory (STM)** using a linear subthreshold **Leaky Integrator (LI)** rather than a spiking Leaky Integrate-and-Fire (LIF) neuron. The repository pairs LTspice circuit schematics with analytical and numerical Python solvers covering time-domain retention, switched-capacitor plasticity, transimpedance Bode plots, and a second-order parallel RLC resonance extension.

---

## Circuit-to-Biology Mapping

<p align="center">
  <img src="docs/figures/fig0_circuit_biology_map.png" alt="Biology to RC, switched-capacitor, and RLC circuit progression" width="94%">
</p>

In a passive neuronal membrane, the lipid bilayer stores charge ($C_m$) while open ion channels leak charge back toward the resting potential ($R_m$, $V_{\text{rest}} = -70\text{ mV}$). Writing KCL at the membrane node gives a first-order linear ODE:

$$C_m \frac{dV(t)}{dt} + \frac{V(t) - V_{\text{rest}}}{R_m} = I_{\text{in}}(t), \qquad \tau = R_m C_m$$

Because this model intentionally omits the nonlinear spike-reset comparator of an LIF neuron, the node acts as a pure linear time-invariant (LTI) analog memory element with transimpedance transfer function:

$$Z(s) = \frac{\Delta V(s)}{I_{\text{in}}(s)} = \frac{R_m}{1 + s R_m C_m}, \qquad f_c = \frac{1}{2\pi R_m C_m}$$

When input current stops at $t_{\text{off}}$ with peak voltage $V_{\text{peak}}$, the voltage decays exponentially toward $V_{\text{rest}}$. For a readout recall threshold $V_{\text{th}}$, the **memory retention duration** is:

$$t_{\text{mem}} = \tau \ln\!\left(\frac{V_{\text{peak}} - V_{\text{rest}}}{V_{\text{th}} - V_{\text{rest}}}\right)$$

---

## Verified LTspice & Python Results

All four schematics in [`ltspice/`](ltspice/) were batch-verified in **LTspice** (`LTspice.exe -b`) and cross-checked against closed-form analytical equations and [`sim/li_model.py`](sim/li_model.py).

| Schematic (`ltspice/`) | Circuit Parameters | Key LTspice Verified Measurements |
| :--- | :--- | :--- |
| [`li_four_stimuli.asc`](ltspice/li_four_stimuli.asc) | `R_m = 20 kOhm`, `C_m = 1 uF`, `tau = 20 ms`, `V_rest = -70 mV`, `I = 1.5 uA` | Single 20 ms pulse peak `-51.04 mV`; 3-pulse burst peak `-52.29 mV`; step steady state `-40.00 mV` (`Delta V = 30 mV`) |
| [`li_switched_cap_plasticity.asc`](ltspice/li_switched_cap_plasticity.asc) | `R_m = 20 kOhm`, `C2 = 1 uF`, `C1 = 2 uF`, `S1`/`S2` stepped at `400 ms` & `800 ms`, `I = 2 uA` | 3 time-constant regimes: `tau = 20 ms` (`0-400 ms`, peak `-30.96 mV`), `40 ms` (`400-800 ms`, peak `-33.52 mV`), `60 ms` (`800-1200 ms`, peak `-36.37 mV`) |
| [`li_ac_bode.asc`](ltspice/li_ac_bode.asc) | `R_m = 20 kOhm`, stepped `C_m = 0.5 / 1 / 2 / 3 uF`, `.ac dec 100 0.1 10k` | DC gain `86.02 dBOhm`; `-3 dB` cutoffs at `15.92 / 7.96 / 3.98 / 2.66 Hz` with `-45 deg` phase and `-20 dB/dec` slope |
| [`li_rlc_resonance.asc`](ltspice/li_rlc_resonance.asc) | `C_m = 1 uF`, `L_h = 100 H` (`f_0 = 15.92 Hz`), stepped `R_m = 2 / 5 / 25 kOhm` | Overdamped (`zeta=2.5`, `66.02 dB`), critical (`zeta=1.0`, `73.98 dB`), underdamped (`zeta=0.2, Q=2.5`, peak `87.96 dB` at `16.0 Hz`) |

### 1. Time-Domain Response Across Four Canonical Stimuli
<p align="center">
  <img src="docs/figures/fig1_four_stimuli_response.png" alt="Four-stimulus RC leaky integrator transient responses" width="90%">
</p>

### 2. Memory Retention Duration and Cue-Triggered Recall
After input removal, longer $\tau$ extends the retention window above $V_{\text{th}}$. Even after a trace decays below $V_{\text{th}}$, lingering subthreshold charge on $C_m$ allows a weak secondary cue pulse (insufficient to cross $V_{\text{th}}$ from rest) to push the node back over threshold.

<p align="center">
  <img src="docs/figures/fig2_memory_duration_recall.png" alt="Memory retention duration and cue-triggered recall" width="92%">
</p>

### 3. Switched-Capacitor Plasticity (`tau = 20 -> 40 -> 60 ms`)
Switching between `C2 = 1 uF`, `C1 = 2 uF`, and `C1 || C2 = 3 uF` tunes $\tau$ in hardware, modeling transitions between rapid forgetting and strengthened short-term retention.

<p align="center">
  <img src="docs/figures/fig3_switched_cap_plasticity.png" alt="Three-regime switched-capacitor plasticity transient response" width="90%">
</p>

### 4. Frequency-Domain Bode Analysis and 2nd-Order RLC Extension
Longer memory ($\tau \uparrow$) lowers the `-3 dB` cutoff frequency ($f_c = 1/(2\pi\tau) \downarrow$), trading attack speed and bandwidth for retention time and high-frequency noise attenuation. Adding a parallel inductive branch ($L_h$, analogous to hyperpolarization-activated $I_h$ currents) converts monotonic leaky decay into second-order damped or resonant dynamics.

<p align="center">
  <img src="docs/figures/fig4_bode_rc_sweep.png" alt="RC leaky integrator Bode magnitude and phase across time constants" width="88%">
</p>
<p align="center">
  <img src="docs/figures/fig5_rlc_damping_bode.png" alt="Second-order parallel RLC step response and Bode magnitude" width="92%">
</p>

---

## Repository Structure

```text
leaky-integrator-stm-circuit/
├── .github/workflows/ci.yml                 # Automated pytest CI (ODE, t_mem, Bode, RLC, hygiene)
├── LICENSE                                  # MIT License
├── requirements.txt                         # numpy, scipy, matplotlib, pytest
├── ltspice/
│   ├── li_four_stimuli.asc                  # 4-stimulus RC LI schematic (mV/uA/kOhm)
│   ├── li_switched_cap_plasticity.asc       # 3-regime switched-capacitor schematic
│   ├── li_ac_bode.asc                       # AC Bode sweep across C_m = 0.5..3 uF
│   ├── li_rlc_resonance.asc                 # 2nd-order parallel RLC damping sweep
│   └── original_drafts/                     # Unmodified Draft2.asc and Draft4.asc
├── sim/
│   ├── li_model.py                          # Exact exponential RC, switched-cap, Bode, and RK4 RLC solvers
│   ├── generate_figures.py                  # Regenerates all figures in docs/figures/
│   └── original_scripts/                    # Original matlab.py and simul.py
├── docs/
│   ├── TECHNICAL_ANALYSIS.md                # Full circuit derivations (KCL, t_mem, charge sharing, Bode, RLC)
│   └── figures/                             # Generated IEEE-style figures + biological STM reference plot
├── presentation/
│   ├── leaky_integrator_stm_slides.pptx     # 10-slide Phase 1 + Phase 2 project presentation
│   └── leaky_integrator_stm_slides.pdf      # Exported matching PDF
└── tests/
    └── test_li_physics.py                   # Physics, figure regeneration, netlist, and hygiene test suite
```

---

## Quick Start

### Python Simulation, Figures, and Tests

```bash
pip install -r requirements.txt

# Regenerate all 6 figures into docs/figures/
python sim/generate_figures.py

# Run verification test suite
pytest -v tests/test_li_physics.py
```

### Running the Schematics in LTspice

Open any `.asc` file in `ltspice/` with LTspice (v17 or v24+) and press **Run**, or run headless from the command line:

```powershell
LTspice.exe -b ltspice\li_four_stimuli.asc
LTspice.exe -b ltspice\li_switched_cap_plasticity.asc
LTspice.exe -b ltspice\li_ac_bode.asc
LTspice.exe -b ltspice\li_rlc_resonance.asc
```

---

## Documentation and Slides

- Detailed circuit derivations and modeling notes: [`docs/TECHNICAL_ANALYSIS.md`](docs/TECHNICAL_ANALYSIS.md)
- Project presentation (10 slides): [`presentation/leaky_integrator_stm_slides.pdf`](presentation/leaky_integrator_stm_slides.pdf) | [`presentation/leaky_integrator_stm_slides.pptx`](presentation/leaky_integrator_stm_slides.pptx)

---

## References

1. L. Lapicque, *"Recherches quantitatives sur l'excitation electrique des nerfs traitee comme une polarisation,"* J. Physiol. Pathol. Gen., vol. 9, pp. 620-635, 1907.
2. P. Dayan and L. F. Abbott, *Theoretical Neuroscience: Computational and Mathematical Modeling of Neural Systems*, MIT Press, 2001.
3. L. F. Abbott and W. G. Regehr, *"Synaptic computation,"* Nature, vol. 431, pp. 796-803, 2004.

---

## Team

- Sahil Chauhan
- Abel Aliyas
- Saharsh Hiremath
