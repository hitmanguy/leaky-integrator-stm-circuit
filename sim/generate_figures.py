"""Generate crisp IEEE-style figures for the Leaky Integrator STM circuit study."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle
import numpy as np

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

from li_model import (
    measure_memory_duration,
    memory_duration_analytical,
    rc_bode,
    rlc_parallel_bode,
    rlc_parallel_params,
    simulate_rc_li,
    simulate_rlc_parallel_step,
    simulate_switched_cap_li,
)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["mathtext.fontset"] = "cm"
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

NAVY = "#1B365D"
ORANGE = "#C2410C"
TEAL = "#0F766E"
SLATE = "#475569"
CRIMSON = "#B91C1C"
INK = "#111827"


def make_fig0_circuit_biology_map(out_path: Path) -> None:
    """Sharp IEEE/TikZ-style mapping from biological STM to RC, Switched-Cap, and RLC circuits."""
    fig, ax = plt.subplots(figsize=(10.6, 5.2), dpi=240)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    def sharp_box(x, y, w, h, title, body, edge=INK, fill="white", title_color=INK):
        ax.add_patch(Rectangle((x, y), w, h, facecolor=fill, edgecolor=edge, lw=1.25, zorder=3))
        ax.text(x + w / 2, y + h - 0.28, title, ha="center", va="center", fontsize=9.3, fontweight="bold", color=title_color, zorder=4)
        ax.plot([x + 0.12, x + w - 0.12], [y + h - 0.50, y + h - 0.50], color="#CBD5E1", lw=0.8, zorder=4)
        ax.text(x + w / 2, y + (h - 0.54) / 2, body, ha="center", va="center", fontsize=8.0, color="#1F2937", linespacing=1.45, zorder=4)

    def arrow(x1, y1, x2, y2, color=INK):
        ax.add_patch(
            FancyArrowPatch(
                (x1, y1),
                (x2, y2),
                arrowstyle="-|>,head_length=5.5,head_width=3.2",
                color=color,
                lw=1.25,
                zorder=5,
            )
        )

    ax.text(5.3, 4.92, "Leaky Integrator as Short-Term Memory: Biology-to-Circuit Progression",
            ha="center", va="center", fontsize=11.0, fontweight="bold", color=NAVY)

    # Top row: 3 progression stages
    sharp_box(
        0.30, 2.55, 2.95, 2.05,
        "1. Biological STM Neuron",
        "Synaptic burst -> $I_{\\mathrm{in}}(t)$\nLipid bilayer -> $C_m$\nLeak channels -> $g_L = 1/R_m$\nResting state -> $V_{\\mathrm{rest}} = -70\\,\\mathrm{mV}$",
        edge=SLATE, fill="#F8FAFC", title_color=INK,
    )
    sharp_box(
        3.82, 2.55, 2.96, 2.05,
        "2. RC Leaky Integrator (LI)",
        "$C_m \\frac{dV}{dt} + \\frac{V - V_{\\mathrm{rest}}}{R_m} = I_{\\mathrm{in}}(t)$\n$\\tau = R_m C_m = 20\\,\\mathrm{ms}$\n$Z(s) = \\frac{R_m}{1 + s\\tau},\\ f_c = 7.96\\,\\mathrm{Hz}$",
        edge=NAVY, fill="white", title_color=NAVY,
    )
    sharp_box(
        7.35, 2.55, 2.95, 2.05,
        "3. Plasticity & RLC Extensions",
        "Switched-Cap ($S_1, S_2$): $C_{\\mathrm{eff}} = 1,2,3\\,\\mu\\mathrm{F}$\n$\\tau = 20 \\to 40 \\to 60\\,\\mathrm{ms}$\nParallel $L_h$: 2nd-order RLC\n$f_0 = 1/(2\\pi\\sqrt{LC}),\\ Q = R\\sqrt{C/L}$",
        edge=CRIMSON, fill="white", title_color=CRIMSON,
    )

    arrow(3.25, 3.58, 3.82, 3.58, color=INK)
    arrow(6.78, 3.58, 7.35, 3.58, color=NAVY)

    # Bottom panel: Clean circuit schematic diagram (RC + Switched-Cap + Optional L)
    ax.add_patch(Rectangle((0.30, 0.35), 10.0, 1.85, facecolor="#FAFBFD", edgecolor="#94A3B8", lw=0.9, ls="--", zorder=1))
    ax.text(0.48, 2.02, "Equivalent Parallel Circuit Topology (LTspice: li_four_stimuli.asc, li_switched_cap_plasticity.asc, li_rlc_resonance.asc)",
            fontsize=8.0, fontweight="bold", color=NAVY, va="center")

    # Rails
    y_top, y_bot = 1.62, 0.72
    ax.plot([1.2, 9.2], [y_top, y_top], color=INK, lw=1.4, zorder=3)
    ax.plot([1.2, 9.2], [y_bot, y_bot], color=INK, lw=1.4, zorder=3)
    ax.text(9.35, y_top, r"$V_{\mathrm{mem}}(t)$", fontsize=9.0, fontweight="bold", color=NAVY, va="center")
    ax.text(9.35, y_bot, r"$V_{\mathrm{rest}} = -70\,\mathrm{mV}$", fontsize=8.2, color=SLATE, va="center")

    # Branch positions
    branches = [
        (1.6, r"$I_{\mathrm{in}}(t)$", "Pulse / Train\nStep / Impulse", INK),
        (3.5, r"$R_m = 20\,\mathrm{k}\Omega$", "Leakage path\n(forgetting)", ORANGE),
        (5.4, r"$C_2 = 1\,\mu\mathrm{F}$" + "\n+ " + r"$S_2$", "Base STM\n" + r"$\tau=20\,\mathrm{ms}$", NAVY),
        (7.1, r"$C_1 = 2\,\mu\mathrm{F}$" + "\n+ " + r"$S_1$", "Plasticity branch\n" + r"$\tau=40/60\,\mathrm{ms}$", TEAL),
        (8.8, r"$L_h = 100\,\mathrm{H}$", "Optional RLC\n(resonance)", CRIMSON),
    ]
    for bx, label, desc, col in branches:
        ax.plot([bx, bx], [y_top, y_top - 0.18], color=col, lw=1.25, zorder=3)
        ax.plot([bx, bx], [y_bot, y_bot + 0.18], color=col, lw=1.25, zorder=3)
        ax.add_patch(Rectangle((bx - 0.56, y_bot + 0.18), 1.12, 0.54, facecolor="white", edgecolor=col, lw=1.15, zorder=4))
        ax.text(bx, y_bot + 0.45, label, ha="center", va="center", fontsize=7.5, fontweight="bold", color=col, zorder=5)
        ax.text(bx, y_bot - 0.19, desc, ha="center", va="center", fontsize=6.8, color=SLATE, linespacing=1.15, zorder=5)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(out_path, dpi=240)
    plt.close(fig)


def make_fig1_four_stimuli(out_path: Path) -> None:
    """4-panel transient response matching li_four_stimuli.asc (R=20k, C=1uF, tau=20ms)."""
    t = np.linspace(0.0, 0.200, 4001)
    t_ms = t * 1e3
    r_m, c_m, v_rest = 20e3, 1e-6, -0.070

    i_pulse = np.where((t >= 0.020) & (t <= 0.040), 1.5e-6, 0.0)
    i_train = np.where(
        ((t >= 0.010) & (t <= 0.020))
        | ((t >= 0.030) & (t <= 0.040))
        | ((t >= 0.050) & (t <= 0.060)),
        1.5e-6,
        0.0,
    )
    i_step = np.where(t >= 0.020, 1.5e-6, 0.0)
    i_imp = np.where((t >= 0.020) & (t <= 0.0205), 30e-6, 0.0)

    cases = [
        ("(a) Single Rectangular Pulse (20 ms)", i_pulse, 0.040),
        ("(b) 3-Pulse Burst (Temporal Summation)", i_train, 0.060),
        ("(c) Step Current ($\\Delta V_{\\mathrm{ss}} = I R = 30\\,\\mathrm{mV}$)", i_step, None),
        ("(d) Narrow Impulse ($h(t) = \\frac{1}{C}e^{-t/\\tau}$)", i_imp, 0.0205),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(10.5, 6.2), dpi=220, sharex=True)
    for ax, (title, i_arr, t_off) in zip(axes.flat, cases):
        v_mv = simulate_rc_li(t, i_arr, r_m=r_m, c_m=c_m, v_rest=v_rest) * 1e3
        ax.plot(t_ms, v_mv, color=NAVY, lw=2.0, label=r"$V_{\mathrm{mem}}(t)$")
        ax.axhline(-70.0, color=SLATE, ls="--", lw=1.0, label=r"$V_{\mathrm{rest}} = -70\,\mathrm{mV}$")

        # Shade input stimulus intervals subtly
        active = i_arr > 0
        if np.any(active):
            ax.fill_between(t_ms, -72.0, -37.0, where=active, color=TEAL, alpha=0.10, label="Input active")

        if t_off is not None:
            idx_off = int(np.searchsorted(t, t_off))
            v_pk = v_mv[idx_off]
            t_tau = (t_off + r_m * c_m) * 1e3
            v_tau = -70.0 + (v_pk + 70.0) * np.exp(-1.0)
            ax.scatter([t_off * 1e3, t_tau], [v_pk, v_tau], color=ORANGE, s=28, zorder=5)
            ax.annotate(
                f"Peak {v_pk:.1f} mV\n$t_{{off}}+\\tau$: {v_tau:.1f} mV",
                xy=(t_tau, v_tau),
                xytext=(t_tau + 16, v_tau + 4.5),
                fontsize=7.6,
                color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9),
            )
        else:
            ax.axhline(-40.0, color=ORANGE, ls=":", lw=1.2)
            ax.text(122, -43.5, r"Steady state $-40.0\,\mathrm{mV}$", fontsize=7.8, color=ORANGE)

        ax.set_title(title, fontsize=9.8, fontweight="bold", color=INK)
        ax.set_ylim(-73, -36)
        ax.grid(True, alpha=0.25)

    axes[0, 0].set_ylabel("Membrane Voltage (mV)")
    axes[1, 0].set_ylabel("Membrane Voltage (mV)")
    axes[1, 0].set_xlabel("Time (ms)")
    axes[1, 1].set_xlabel("Time (ms)")
    axes[0, 0].legend(fontsize=7.5, loc="upper right", frameon=True)
    fig.suptitle(r"RC Leaky Integrator Responses Across Four Canonical Stimuli ($R_m = 20\,\mathrm{k}\Omega,\ C_m = 1\,\mu\mathrm{F},\ \tau = 20\,\mathrm{ms}$)",
                 fontsize=11.0, fontweight="bold", color=NAVY, y=0.98)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(out_path, dpi=220)
    plt.close(fig)


def make_fig2_memory_duration_and_recall(out_path: Path) -> None:
    """Two-panel plot: (a) Quantitative memory duration t_mem vs tau; (b) Cue-triggered recall from sub-threshold residual trace."""
    t = np.linspace(0.0, 0.220, 4401)
    t_ms = t * 1e3
    r_m, v_rest = 20e3, -0.070
    v_th = -0.062  # Readout threshold (-62 mV, 8 mV above V_rest)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.4), dpi=220)

    # Panel (a): 3-pulse train followed by decay for tau = 20, 40, 60 ms
    i_burst = np.where(
        ((t >= 0.010) & (t <= 0.025)) | ((t >= 0.035) & (t <= 0.050)) | ((t >= 0.060) & (t <= 0.075)),
        2.0e-6,
        0.0,
    )
    t_off = 0.075
    for c_m, col, lab in (
        (1e-6, ORANGE, r"$\tau = 20\,\mathrm{ms}$ ($C=1\,\mu\mathrm{F}$)"),
        (2e-6, TEAL, r"$\tau = 40\,\mathrm{ms}$ ($C=2\,\mu\mathrm{F}$)"),
        (3e-6, NAVY, r"$\tau = 60\,\mathrm{ms}$ ($C=3\,\mu\mathrm{F}$)"),
    ):
        v = simulate_rc_li(t, i_burst, r_m=r_m, c_m=c_m, v_rest=v_rest)
        t_mem_ms = measure_memory_duration(t, v, t_off=t_off, v_th=v_th) * 1e3
        ax1.plot(t_ms, v * 1e3, color=col, lw=2.0, label=f"{lab}  ($t_{{\\mathrm{{mem}}}}={t_mem_ms:.1f}$ ms)")

    ax1.axhline(v_th * 1e3, color=CRIMSON, ls="--", lw=1.2, label=r"Recall threshold $V_{\mathrm{th}}=-62\,\mathrm{mV}$")
    ax1.axvline(t_off * 1e3, color=SLATE, ls=":", lw=1.0)
    ax1.set_title("(a) Memory Retention Duration $t_{\\mathrm{mem}}$ After Input Removal", fontsize=9.6, fontweight="bold", color=INK)
    ax1.set_xlabel("Time (ms)")
    ax1.set_ylabel("Membrane Voltage (mV)")
    ax1.set_ylim(-72, -38)
    ax1.grid(True, alpha=0.25)
    ax1.legend(fontsize=7.3, loc="upper right")

    # Panel (b): Cue-triggered recall from lingering sub-threshold residual charge
    c_m = 2e-6  # tau = 40 ms
    i_cue_only = np.where((t >= 0.110) & (t <= 0.125), 0.75e-6, 0.0)
    i_enc_and_cue = np.where((t >= 0.015) & (t <= 0.055), 1.8e-6, 0.0) + i_cue_only

    v_cue = simulate_rc_li(t, i_cue_only, r_m=r_m, c_m=c_m, v_rest=v_rest) * 1e3
    v_both = simulate_rc_li(t, i_enc_and_cue, r_m=r_m, c_m=c_m, v_rest=v_rest) * 1e3

    ax2.plot(t_ms, v_both, color=NAVY, lw=2.1, label="Encoded trace + weak cue")
    ax2.plot(t_ms, v_cue, color=SLATE, ls="--", lw=1.6, label="Weak cue alone (from $V_{\\mathrm{rest}}$)")
    ax2.axhline(v_th * 1e3, color=CRIMSON, ls="--", lw=1.2, label=r"Recall threshold $V_{\mathrm{th}}=-62\,\mathrm{mV}$")
    ax2.fill_between(t_ms, -70.0, v_both, where=(t_ms >= 92) & (t_ms <= 110) & (v_both < -62.0),
                     color=ORANGE, alpha=0.22, label="Residual sub-threshold trace")
    ax2.annotate("Cue lifts residual\ntrace above $V_{\\mathrm{th}}$",
                 xy=(125, v_both[int(np.searchsorted(t_ms, 125))]),
                 xytext=(138, -51),
                 fontsize=7.6, color=NAVY,
                 arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0))
    ax2.set_title("(b) Cue-Triggered Recall from Residual Charge ($\\tau = 40\\,\\mathrm{ms}$)", fontsize=9.6, fontweight="bold", color=INK)
    ax2.set_xlabel("Time (ms)")
    ax2.set_ylabel("Membrane Voltage (mV)")
    ax2.set_ylim(-72, -43)
    ax2.grid(True, alpha=0.25)
    ax2.legend(fontsize=7.3, loc="upper right")

    fig.tight_layout()
    fig.savefig(out_path, dpi=220)
    plt.close(fig)


def make_fig3_switched_cap(out_path: Path) -> None:
    """3-regime switched-capacitor neuroplasticity response matching li_switched_cap_plasticity.asc."""
    t = np.linspace(0.0, 1.200, 12001)
    t_ms = t * 1e3
    # PULSE(0 2u 20m 1u 1u 100m 200m)
    phase = np.mod(t - 0.020, 0.200)
    i_in = np.where((t >= 0.020) & (phase <= 0.100), 2.0e-6, 0.0)
    s1_on = t >= 0.400
    s2_on = (t < 0.400) | (t >= 0.800)

    v_mv = simulate_switched_cap_li(t, i_in, s1_on, s2_on, r_m=20e3, c1=2e-6, c2=1e-6, v_rest=-0.070) * 1e3

    fig, (ax_v, ax_s) = plt.subplots(2, 1, figsize=(10.5, 5.2), dpi=220, sharex=True, gridspec_kw={"height_ratios": [3.0, 1.1]})

    ax_v.axvspan(0, 400, color="#F8FAFC", alpha=0.9, zorder=0)
    ax_v.axvspan(400, 800, color="#F1F5F9", alpha=0.8, zorder=0)
    ax_v.axvspan(800, 1200, color="#E2E8F0", alpha=0.45, zorder=0)

    ax_v.plot(t_ms, v_mv, color=NAVY, lw=2.0, label=r"$V_{\mathrm{mem}}(t)$")
    ax_v.axhline(-70.0, color=SLATE, ls="--", lw=0.9)
    ax_v.axvline(400, color=CRIMSON, ls=":", lw=1.1)
    ax_v.axvline(800, color=CRIMSON, ls=":", lw=1.1)

    ax_v.text(200, -22.2, "Regime 1: $S_2$ ON\n$C_{\\mathrm{eff}} = 1\\,\\mu\\mathrm{F},\\ \\tau = 20\\,\\mathrm{ms}$", ha="center", va="top", fontsize=8.4, fontweight="bold", color=ORANGE)
    ax_v.text(600, -22.2, "Regime 2: $S_1$ ON\n$C_{\\mathrm{eff}} = 2\\,\\mu\\mathrm{F},\\ \\tau = 40\\,\\mathrm{ms}$", ha="center", va="top", fontsize=8.4, fontweight="bold", color=TEAL)
    ax_v.text(1000, -22.2, "Regime 3: $S_1$ & $S_2$ ON\n$C_{\\mathrm{eff}} = 3\\,\\mu\\mathrm{F},\\ \\tau = 60\\,\\mathrm{ms}$", ha="center", va="top", fontsize=8.4, fontweight="bold", color=NAVY)

    ax_v.set_ylabel("Membrane Voltage (mV)")
    ax_v.set_ylim(-73, -20.5)
    ax_v.grid(True, alpha=0.25)
    ax_v.set_title("Switched-Capacitor Plasticity: Tuning Memory Time Constant Across 3 Regimes (0 to 1200 ms)",
                   fontsize=10.5, fontweight="bold", color=NAVY)

    ax_s.step(t_ms, s1_on.astype(float) * 5.0, where="post", color=TEAL, lw=1.8, label="$V_1$ ($S_1$: $2\\,\\mu\\mathrm{F}$)")
    ax_s.step(t_ms, s2_on.astype(float) * 5.0, where="post", color=ORANGE, ls="--", lw=1.8, label="$V_2$ ($S_2$: $1\\,\\mu\\mathrm{F}$)")
    ax_s.set_ylabel("Switch Ctrl (V)")
    ax_s.set_xlabel("Time (ms)")
    ax_s.set_ylim(-0.6, 6.2)
    ax_s.set_yticks([0, 5])
    ax_s.grid(True, alpha=0.25)
    ax_s.legend(fontsize=8.0, loc="center right", ncol=2)

    fig.tight_layout()
    fig.savefig(out_path, dpi=220)
    plt.close(fig)


def make_fig4_bode_rc(out_path: Path) -> None:
    """Bode magnitude & phase across tau = 10, 20, 40, 60 ms matching li_ac_bode.asc."""
    freqs = np.logspace(-1, 4, 800)
    r_m = 20e3
    configs = [
        (0.5e-6, SLATE, r"$\tau=10\,\mathrm{ms}$ ($C=0.5\,\mu\mathrm{F},\ f_c=15.92\,\mathrm{Hz}$)"),
        (1.0e-6, ORANGE, r"$\tau=20\,\mathrm{ms}$ ($C=1.0\,\mu\mathrm{F},\ f_c=7.96\,\mathrm{Hz}$)"),
        (2.0e-6, TEAL, r"$\tau=40\,\mathrm{ms}$ ($C=2.0\,\mu\mathrm{F},\ f_c=3.98\,\mathrm{Hz}$)"),
        (3.0e-6, NAVY, r"$\tau=60\,\mathrm{ms}$ ($C=3.0\,\mu\mathrm{F},\ f_c=2.65\,\mathrm{Hz}$)"),
    ]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.6, 5.8), dpi=220, sharex=True)
    for c_m, col, lab in configs:
        mag, phase, f_c = rc_bode(freqs, r_m=r_m, c_m=c_m)
        ax1.semilogx(freqs, mag, color=col, lw=2.0, label=lab)
        ax2.semilogx(freqs, phase, color=col, lw=2.0)
        dc_db = 20.0 * np.log10(r_m)
        ax1.scatter([f_c], [dc_db - 3.0103], color=col, s=26, zorder=5)
        ax2.scatter([f_c], [-45.0], color=col, s=26, zorder=5)

    ax1.axhline(20.0 * np.log10(r_m) - 3.0103, color=CRIMSON, ls=":", lw=1.0)
    ax1.text(0.13, 76.5, r"$-3\,\mathrm{dB}$ line ($83.01\,\mathrm{dB}\Omega$)", fontsize=8.0, color=CRIMSON)
    ax1.annotate("$-20\\,\\mathrm{dB/dec}$ roll-off\n(high-frequency noise rejection)",
                 xy=(300, 49), xytext=(450, 68), fontsize=8.0, color=INK,
                 arrowprops=dict(arrowstyle="->", color=INK, lw=0.9))
    ax1.set_ylabel(r"Magnitude $|Z(j\omega)|$ ($\mathrm{dB}\Omega$)")
    ax1.set_ylim(10, 92)
    ax1.grid(True, which="both", alpha=0.25)
    ax1.legend(fontsize=8.0, loc="lower left")
    ax1.set_title(r"RC Leaky Integrator Transimpedance Bode Plot: $Z(s) = R_m / (1 + s R_m C_m)$ ($R_m = 20\,\mathrm{k}\Omega$)",
                  fontsize=10.3, fontweight="bold", color=NAVY)

    ax2.axhline(-45.0, color=CRIMSON, ls=":", lw=1.0)
    ax2.text(0.13, -41.5, r"$-45^\circ$ at $f = f_c$", fontsize=8.0, color=CRIMSON)
    ax2.set_ylabel("Phase (deg)")
    ax2.set_xlabel("Frequency (Hz)")
    ax2.set_yticks([0, -30, -45, -60, -90])
    ax2.set_ylim(-95, 5)
    ax2.grid(True, which="both", alpha=0.25)

    fig.tight_layout()
    fig.savefig(out_path, dpi=220)
    plt.close(fig)


def make_fig5_rlc_damping(out_path: Path) -> None:
    """2nd-order RLC extension: step response & Bode magnitude showing overdamped, critical, and underdamped resonance."""
    c_m, l_h = 1e-6, 100.0  # f_0 = 15.92 Hz
    t = np.linspace(0.0, 0.160, 4001)
    t_ms = t * 1e3
    i_step = np.where(t >= 0.005, 1.0e-6, 0.0)
    freqs = np.logspace(-0.3, 3.0, 800)

    regimes = [
        (2e3, SLATE, "--", "Overdamped"),
        (5e3, TEAL, "-", "Critically damped"),
        (25e3, CRIMSON, "-", "Underdamped"),
    ]

    fig, (ax_t, ax_f) = plt.subplots(1, 2, figsize=(11.0, 4.5), dpi=220)
    for r_m, col, ls, name in regimes:
        p = rlc_parallel_params(r_m, l_h, c_m)
        v_mv = (simulate_rlc_parallel_step(t, i_step, r_m, l_h, c_m, v_rest=-0.070) + 0.070) * 1e3
        mag_db, _ = rlc_parallel_bode(freqs, r_m, l_h, c_m)
        lab = f"{name} ($R={r_m/1e3:g}\\,\\mathrm{{k}}\\Omega,\\ \\zeta={p['zeta']:.2f},\\ Q={p['Q']:.2f}$)"
        ax_t.plot(t_ms, v_mv, color=col, ls=ls, lw=2.0, label=lab)
        ax_f.semilogx(freqs, mag_db, color=col, ls=ls, lw=2.0, label=lab)

    # Also overlay pure RC (L -> inf) for direct comparison on time plot
    v_rc = (simulate_rc_li(t, i_step, r_m=20e3, c_m=c_m, v_rest=-0.070) + 0.070) * 1e3
    ax_t.plot(t_ms, v_rc, color=NAVY, ls=":", lw=1.7, label=r"Pure RC LI ($R=20\,\mathrm{k}\Omega$, no $L$)")

    ax_t.axhline(0.0, color="#94A3B8", lw=0.8)
    ax_t.set_ylim(-5.5, 27.5)
    ax_t.set_title("(a) Step Response $\\Delta V(t)$: Damping Regimes vs. Pure RC", fontsize=9.6, fontweight="bold", color=INK)
    ax_t.set_xlabel("Time (ms)")
    ax_t.set_ylabel(r"$\Delta V(t) = V_{\mathrm{mem}} - V_{\mathrm{rest}}$ (mV)")
    ax_t.grid(True, alpha=0.25)
    ax_t.legend(fontsize=7.2, loc="upper right")

    f0 = rlc_parallel_params(5e3, l_h, c_m)["f_0"]
    ax_f.axvline(f0, color=NAVY, ls=":", lw=1.1)
    ax_f.text(f0 * 1.12, 42, f"$f_0 = {f0:.2f}\\,\\mathrm{{Hz}}$", fontsize=8.2, color=NAVY, fontweight="bold")
    ax_f.set_title(r"(b) Parallel RLC Transimpedance Magnitude $|Z(j\omega)|$", fontsize=9.6, fontweight="bold", color=INK)
    ax_f.set_xlabel("Frequency (Hz)")
    ax_f.set_ylabel(r"Magnitude $|Z(j\omega)|$ ($\mathrm{dB}\Omega$)")
    ax_f.set_ylim(30, 93)
    ax_f.grid(True, which="both", alpha=0.25)
    ax_f.legend(fontsize=7.2, loc="lower center")

    fig.suptitle(r"2nd-Order Parallel RLC Extension ($C_m = 1\,\mu\mathrm{F},\ L_h = 100\,\mathrm{H},\ f_0 = 15.92\,\mathrm{Hz}$)",
                 fontsize=10.8, fontweight="bold", color=NAVY, y=0.98)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(out_path, dpi=220)
    plt.close(fig)


def main(out_dir: str | Path | None = None) -> None:
    target = Path(out_dir) if out_dir else (THIS_DIR.parent / "docs" / "figures")
    target.mkdir(parents=True, exist_ok=True)
    make_fig0_circuit_biology_map(target / "fig0_circuit_biology_map.png")
    make_fig1_four_stimuli(target / "fig1_four_stimuli_response.png")
    make_fig2_memory_duration_and_recall(target / "fig2_memory_duration_recall.png")
    make_fig3_switched_cap(target / "fig3_switched_cap_plasticity.png")
    make_fig4_bode_rc(target / "fig4_bode_rc_sweep.png")
    make_fig5_rlc_damping(target / "fig5_rlc_damping_bode.png")
    print(f"Generated 6 figures in {target}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
