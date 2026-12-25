# Technical Circuit Analysis: Leaky Integrator as Short-Term Memory

## 1. Passive RC Leaky Integrator (Time Domain)

Consider a parallel $R_m C_m$ node tied to a resting potential $V_{\text{rest}} = -70\text{ mV}$ and driven by synaptic input current $I_{\text{in}}(t)$. Applying KCL at the membrane node $V(t)$:

$$C_m \frac{dV(t)}{dt} + \frac{V(t) - V_{\text{rest}}}{R_m} = I_{\text{in}}(t)$$

Defining $\Delta V(t) = V(t) - V_{\text{rest}}$ and membrane time constant $\tau = R_m C_m$:

$$\tau \frac{d\Delta V(t)}{dt} + \Delta V(t) = R_m I_{\text{in}}(t)$$

### Canonical Solutions (`R_m = 20 kOhm`, `C_m = 1 uF`, `tau = 20 ms`)

1. **Step current** $I_{\text{in}}(t) = I_0 u(t)$:
   $$\Delta V(t) = I_0 R_m \left(1 - e^{-t/\tau}\right)$$
   For $I_0 = 1.5\text{ }\mu\text{A}$, $\Delta V_{\text{ss}} = 30\text{ mV}$, so $V(t)$ rises from $-70\text{ mV}$ to $-40\text{ mV}$.

2. **Rectangular pulse** of width $T_p$ starting at $t_0$:
   - During pulse ($t_0 \le t \le t_0 + T_p$): $\Delta V(t) = I_0 R_m (1 - e^{-(t-t_0)/\tau})$.
   - Peak at $t_{\text{off}} = t_0 + T_p$: $\Delta V_{\text{peak}} = I_0 R_m (1 - e^{-T_p/\tau})$. For $T_p = \tau = 20\text{ ms}$, $\Delta V_{\text{peak}} = 30(1 - e^{-1}) = 18.964\text{ mV}$ ($V_{\text{peak}} = -51.036\text{ mV}$).
   - Decay after removal ($t > t_{\text{off}}$): $\Delta V(t) = \Delta V_{\text{peak}} e^{-(t - t_{\text{off}})/\tau}$.

3. **Impulse response** ($Q_0 = \int I_{\text{in}} dt$):
   $$h(t) = \frac{1}{C_m} e^{-t/\tau} u(t), \qquad \Delta V(t) = (h * I_{\text{in}})(t)$$

4. **Periodic pulse train (temporal summation):**
   With pulse duration $T_{\text{on}}$ and period $T$, the peak after $N$ identical pulses follows a geometric sum:
   $$\Delta V_{\text{peak}}[N] = I_0 R_m \left(1 - e^{-T_{\text{on}}/\tau}\right) \frac{1 - e^{-N T/\tau}}{1 - e^{-T/\tau}}$$
   When inter-pulse interval $T_{\text{off}} \lesssim \tau$, charge accumulates across pulses before fully leaking away.

5. **Memory retention duration ($t_{\text{mem}}$):**
   Solving $\Delta V_{\text{peak}} e^{-t_{\text{mem}}/\tau} = V_{\text{th}} - V_{\text{rest}}$ gives:
   $$t_{\text{mem}} = \tau \ln\!\left(\frac{V_{\text{peak}} - V_{\text{rest}}}{V_{\text{th}} - V_{\text{rest}}}\right)$$
   At $t = t_{\text{off}} + \tau$, the decay slope is $\left.\frac{dV}{dt}\right|_{t_{\text{off}}^+} = -\frac{\Delta V_{\text{peak}}}{\tau}$ and the residual trace equals $e^{-1} \approx 36.8\%$ of $\Delta V_{\text{peak}}$.

---

## 2. Switched-Capacitor Plasticity and Charge Sharing

In `ltspice/li_switched_cap_plasticity.asc`, two parallel capacitors $C_1 = 2\text{ }\mu\text{F}$ and $C_2 = 1\text{ }\mu\text{F}$ connect to the membrane node through voltage-controlled switches $S_1$ and $S_2$ (`Ron = 0.1 Ohm`, `Roff = 1 MOhm`):

| Window | Active Switches | Effective Capacitance $C_{\text{eff}}$ | Time Constant $\tau = R_m C_{\text{eff}}$ | Cutoff Frequency $f_c$ |
| :--- | :--- | :--- | :--- | :--- |
| `0 - 400 ms` | `S2` ON | `1 uF` | `20 ms` | `7.96 Hz` |
| `400 - 800 ms` | `S1` ON | `2 uF` | `40 ms` | `3.98 Hz` |
| `800 - 1200 ms` | `S1` & `S2` ON | `3 uF` | `60 ms` | `2.65 Hz` |

### Charge Conservation at Switch Closure
When a disconnected capacitor holding voltage $V_{C_1}$ is switched in parallel with an active capacitor holding $V_{C_2}$, charge conservation ($Q_{\text{before}} = Q_{\text{after}}$) produces an instantaneous settling transient to:

$$V_{\text{shared}} = \frac{C_1 V_{C_1} + C_2 V_{C_2}}{C_1 + C_2}$$

with local redistribution time constant $\tau_{\text{share}} = (R_{\text{on},1} + R_{\text{on},2}) \frac{C_1 C_2}{C_1 + C_2} \approx 0.13\text{ }\mu\text{s}$ (orders of magnitude faster than the $20\text{-}60\text{ ms}$ membrane decay).

### Unit-Scaling Provenance Note
The original course drafts preserved under `ltspice/original_drafts/` used `V_rest = -70` (Volts, scaled 1000x in `Draft2.asc`) and `R1 = 20` Ohms (yielding $\tau = 20\text{ }\mu\text{s}$ in `Draft4.asc`). The cleaned schematics in `ltspice/` apply consistent physiological units (`mV`, `uA`, `kOhm`, `uF`) so the $400\text{ ms}$ switch windows directly exhibit the $20 / 40 / 60\text{ ms}$ millisecond retention regimes.

---

## 3. Frequency-Domain Transfer Function and Bode Behavior

Taking the Laplace transform of the RC leaky integrator gives the transimpedance:

$$Z(s) = \frac{\Delta V(s)}{I_{\text{in}}(s)} = \frac{R_m}{1 + s R_m C_m}$$

- **Single LHP pole:** $s_p = -\frac{1}{\tau} = -\frac{1}{R_m C_m}$ (unconditionally BIBO stable for $R_m, C_m > 0$).
- **DC gain:** $|Z(0)| = R_m = 20\text{ k}\Omega \Rightarrow 86.02\text{ dB}\Omega$.
- **Corner frequency (`-3 dB`):** $f_c = \frac{1}{2\pi R_m C_m}$ (`15.92 / 7.96 / 3.98 / 2.65 Hz` for $\tau = 10 / 20 / 40 / 60\text{ ms}$).
- **High-frequency asymptote ($f \gg f_c$):** $|Z(j\omega)| \approx \frac{1}{\omega C_m}$ (`-20 dB/dec` slope, `-90 deg` phase; ideal integrator limit).
- **Memory-bandwidth trade-off:** $t_{\text{mem}} \propto \tau = \frac{1}{2\pi f_c}$. Extending retention time strictly reduces small-signal bandwidth and slows step attack time.

---

## 4. Second-Order Parallel RLC Extension

Adding a parallel inductive branch $L_h$ (analogous to slow restorative $I_h$ currents in resonant neurons) yields:

$$Z_{\text{RLC}}(s) = \left(\frac{1}{R_m} + s C_m + \frac{1}{s L_h}\right)^{-1} = \frac{\frac{1}{C_m} s}{s^2 + \frac{1}{R_m C_m} s + \frac{1}{L_h C_m}}$$

Standard second-order parameters:

$$\omega_0 = \frac{1}{\sqrt{L_h C_m}}, \qquad f_0 = \frac{1}{2\pi\sqrt{L_h C_m}}, \qquad Q = R_m \sqrt{\frac{C_m}{L_h}}, \qquad \zeta = \frac{1}{2Q} = \frac{1}{2 R_m}\sqrt{\frac{L_h}{C_m}}$$

For $C_m = 1\text{ }\mu\text{F}$ and $L_h = 100\text{ H}$ ($f_0 = 15.92\text{ Hz}$):
- **Overdamped** (`R_m = 2 kOhm`, $\zeta = 2.50$, $Q = 0.20$): two distinct negative real poles; sluggish return to zero with no oscillation.
- **Critically damped** (`R_m = 5 kOhm`, $\zeta = 1.00$, $Q = 0.50$): repeated real pole at $-\omega_0$; fastest non-oscillatory return.
- **Underdamped** (`R_m = 25 kOhm`, $\zeta = 0.20$, $Q = 2.50$): complex conjugate poles; bandpass impedance peak (`87.96 dB` at $f_0$) and damped subthreshold ringing in the step response.
