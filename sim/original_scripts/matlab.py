import numpy as np
import matplotlib.pyplot as plt

# ------------------------------------------------------
# Adjustable Parameters
# ------------------------------------------------------
tau = 30#e constant (ms)
V_rest = -65       # Resting potential (mV)
gain = 20          # Input scaling factor (like R or synaptic strength)
pulse_amp = 2.0    # Amplitude of input pulse
pulse_start = 40   # ms
pulse_end = 80     # ms
pulse2_amp = 1.5   # Optional second pulse
pulse2_start = 120
pulse2_end = 160

# ------------------------------------------------------
# Simulation Setup
# ------------------------------------------------------
dt = 0.1
t = np.arange(0, 220, dt)

# Input current array
I = np.zeros_like(t)
I[(t >= pulse_start) & (t <= pulse_end)] = pulse_amp
# I[(t >= pulse2_start) & (t <= pulse2_end)] = pulse2_amp

# Voltage vector
V = np.zeros_like(t)
V[0] = V_rest

# ------------------------------------------------------
# Leaky Integrator Simulation
# ------------------------------------------------------
for i in range(1, len(t)):
    dV = (-(V[i-1] - V_rest) + gain * I[i]) / tau
    V[i] = V[i-1] + dV * dt

# ------------------------------------------------------
# Plotting
# ------------------------------------------------------
fig, ax = plt.subplots(2, 1, figsize=(12, 8), sharex=True)

# --------------- INPUT CURRENT ----------------
ax[0].plot(t, I, color='green', linewidth=2)
ax[0].set_title("Input Current I(t)", fontsize=16)
ax[0].set_ylabel("Current (arb. units)", fontsize=14)
ax[0].grid(True)

# --------------- LEAKY INTEGRATOR RESPONSE ----------------
ax[1].plot(t, V, linewidth=3, color='blue', label="Membrane Voltage V(t)")
ax[1].axhline(V_rest, color='red', linestyle='--', label="Resting Voltage")

ax[1].set_title("Leaky Integrator Output", fontsize=16)
ax[1].set_xlabel("Time (ms)", fontsize=14)
ax[1].set_ylabel("Voltage (mV)", fontsize=14)
ax[1].grid(True)
plt.xlim(80, 220)

# ---------------------- ANNOTATIONS -----------------------
# Integration region (rising)

ax[1].legend(fontsize=12)

plt.tight_layout()
plt.savefig("LeakyIntegrator_ParameterSweep.png", dpi=250)
plt.show()
