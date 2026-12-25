import numpy as np
import matplotlib.pyplot as plt

# ----- Time axis -----
t = np.linspace(0, 50, 2000)

# ----- Voltage array -----
V = np.ones_like(t) * -70  # resting potential

# Regions
pre = (t >= 8) & (t < 12)
spike = (t >= 12) & (t < 14)
peak = (t >= 14) & (t < 15)
decay = (t >= 15) & (t < 35)
rec  = (t >= 35)

# ----- Biological AP shape -----
V[pre]   = -70 + (t[pre] - 8) * 4
V[spike] = -54 + (t[spike] - 12) * 42
V[peak]  = 30
V[decay] = 30 - (t[decay] - 15) * 4
V[rec]   = -50 - (t[rec] - 35) * 1

# ----- Plot -----
plt.figure(figsize=(14,6))

# Main curve (MATLAB blue)
plt.plot(t, V, linewidth=3, color='C0', label="Membrane Voltage")

# Classic light-colored STM regions
plt.fill_between(t[pre], V[pre], -80,
                 color='C0', alpha=0.15,
                 hatch='//', edgecolor='C0',
                 label="Pre-spike STM (Integration)")

plt.fill_between(t[decay], V[decay], -80,
                 color='C1', alpha=0.15,
                 hatch='xx', edgecolor='C1',
                 label="Post-spike STM (Decay)")

# Labels & Title
plt.title("Biological Short-Term Memory in Neuron Voltage", fontsize=20)
plt.xlabel("Time (ms)", fontsize=16)
plt.ylabel("Membrane Voltage (mV)", fontsize=16)

# Grid and standard axes
plt.grid(True, linestyle='--', alpha=0.5)

plt.xticks(fontsize=12)
plt.yticks(fontsize=12)

# Legend
plt.legend(fontsize=12)

plt.tight_layout()
plt.savefig("Biological_STM_MATLAB_Theme.png", dpi=300)
plt.show()
