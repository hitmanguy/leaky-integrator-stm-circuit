"""Analytical and numerical models for RC, switched-capacitor, and RLC Leaky Integrators."""

from __future__ import annotations

import numpy as np


def simulate_rc_li(
    t: np.ndarray,
    i_in: np.ndarray,
    r_m: float = 20e3,
    c_m: float = 1e-6,
    v_rest: float = -0.070,
    v0: float | None = None,
) -> np.ndarray:
    """Integrate C_m dV/dt + (V - V_rest)/R_m = I_in(t) using exact exponential step integration."""
    tau = r_m * c_m
    v = np.empty_like(t, dtype=float)
    v[0] = v_rest if v0 is None else v0
    for k in range(1, len(t)):
        dt = t[k] - t[k - 1]
        i_mid = 0.5 * (i_in[k - 1] + i_in[k])
        v_inf = v_rest + r_m * i_mid
        decay = np.exp(-dt / tau)
        v[k] = v_inf + (v[k - 1] - v_inf) * decay
    return v


def memory_duration_analytical(
    v_peak: float,
    v_th: float,
    v_rest: float = -0.070,
    tau: float = 0.020,
) -> float:
    """Exact decay time t_mem from v_peak down to readout threshold v_th (seconds)."""
    if v_peak <= v_th:
        return 0.0
    if v_th <= v_rest:
        return float("inf")
    return float(tau * np.log((v_peak - v_rest) / (v_th - v_rest)))


def measure_memory_duration(
    t: np.ndarray,
    v: np.ndarray,
    t_off: float,
    v_th: float,
) -> float:
    """Measure retention duration after stimulus removal t_off until V(t) drops below v_th."""
    idx_off = int(np.searchsorted(t, t_off))
    if idx_off >= len(t) or v[idx_off] <= v_th:
        return 0.0
    post_t = t[idx_off:]
    post_v = v[idx_off:]
    below = np.where(post_v <= v_th)[0]
    if len(below) == 0:
        return float(post_t[-1] - t_off)
    j = int(below[0])
    if j == 0:
        return 0.0
    # Linear interpolation for sub-step accuracy
    t0, t1 = post_t[j - 1], post_t[j]
    v0, v1 = post_v[j - 1], post_v[j]
    frac = (v_th - v0) / (v1 - v0) if v1 != v0 else 0.0
    t_cross = t0 + frac * (t1 - t0)
    return float(t_cross - t_off)


def simulate_switched_cap_li(
    t: np.ndarray,
    i_in: np.ndarray,
    s1_on: np.ndarray,
    s2_on: np.ndarray,
    r_m: float = 20e3,
    c1: float = 2e-6,
    c2: float = 1e-6,
    v_rest: float = -0.070,
) -> np.ndarray:
    """Simulate the 3-regime switched-capacitor leaky integrator with charge conservation on switch closure."""
    v_node = np.empty_like(t, dtype=float)
    v_c1 = v_rest
    v_c2 = v_rest
    v_node[0] = v_rest

    prev_s1 = bool(s1_on[0])
    prev_s2 = bool(s2_on[0])

    for k in range(1, len(t)):
        dt = t[k] - t[k - 1]
        cur_s1 = bool(s1_on[k])
        cur_s2 = bool(s2_on[k])

        # Charge redistribution when a capacitor reconnects to the active node
        if (cur_s1 != prev_s1) or (cur_s2 != prev_s2):
            if cur_s1 and cur_s2:
                v_shared = (c1 * v_c1 + c2 * v_c2) / (c1 + c2)
                v_c1 = v_shared
                v_c2 = v_shared
                v_cur = v_shared
            elif cur_s1:
                v_cur = v_c1
            elif cur_s2:
                v_cur = v_c2
            else:
                v_cur = v_rest
        else:
            v_cur = v_node[k - 1]

        c_eff = (c1 if cur_s1 else 0.0) + (c2 if cur_s2 else 0.0)
        i_mid = 0.5 * (i_in[k - 1] + i_in[k])
        if c_eff > 0.0:
            tau = r_m * c_eff
            v_inf = v_rest + r_m * i_mid
            v_next = v_inf + (v_cur - v_inf) * np.exp(-dt / tau)
        else:
            v_next = v_rest + r_m * i_mid

        if cur_s1:
            v_c1 = v_next
        if cur_s2:
            v_c2 = v_next
        v_node[k] = v_next
        prev_s1, prev_s2 = cur_s1, cur_s2

    return v_node


def rc_bode(freqs_hz: np.ndarray, r_m: float = 20e3, c_m: float = 1e-6) -> tuple[np.ndarray, np.ndarray, float]:
    """Transimpedance Bode response Z(jw) = R_m / (1 + jw R_m C_m)."""
    omega = 2.0 * np.pi * freqs_hz
    z = r_m / (1.0 + 1j * omega * r_m * c_m)
    mag_db = 20.0 * np.log10(np.abs(z))
    phase_deg = np.degrees(np.angle(z))
    f_c = 1.0 / (2.0 * np.pi * r_m * c_m)
    return mag_db, phase_deg, f_c


def rlc_parallel_params(r_m: float, l_h: float, c_m: float) -> dict[str, float]:
    """Return natural frequency f_0, omega_0, quality factor Q, and damping ratio zeta for parallel RLC."""
    omega_0 = 1.0 / np.sqrt(l_h * c_m)
    f_0 = omega_0 / (2.0 * np.pi)
    q_factor = r_m * np.sqrt(c_m / l_h)
    zeta = 1.0 / (2.0 * q_factor)
    return {"omega_0": float(omega_0), "f_0": float(f_0), "Q": float(q_factor), "zeta": float(zeta)}


def rlc_parallel_bode(freqs_hz: np.ndarray, r_m: float, l_h: float, c_m: float) -> tuple[np.ndarray, np.ndarray]:
    """Parallel RLC transimpedance Z(jw) = (1/R + jwC + 1/(jwL))^-1."""
    jw = 1j * 2.0 * np.pi * freqs_hz
    y = (1.0 / r_m) + jw * c_m + (1.0 / (jw * l_h))
    z = 1.0 / y
    return 20.0 * np.log10(np.abs(z)), np.degrees(np.angle(z))


def simulate_rlc_parallel_step(
    t: np.ndarray,
    i_in: np.ndarray,
    r_m: float,
    l_h: float,
    c_m: float,
    v_rest: float = -0.070,
) -> np.ndarray:
    """Integrate parallel RLC (C dV/dt + (V-V_rest)/R + i_L = I_in, L di_L/dt = V - V_rest) via RK4."""
    v = np.empty_like(t, dtype=float)
    v[0] = v_rest
    dv = 0.0
    i_l = 0.0

    def deriv(dv_val: float, il_val: float, i_src: float) -> tuple[float, float]:
        ddv = (i_src - dv_val / r_m - il_val) / c_m
        dil = dv_val / l_h
        return ddv, dil

    for k in range(1, len(t)):
        dt = t[k] - t[k - 1]
        i0 = i_in[k - 1]
        im = 0.5 * (i_in[k - 1] + i_in[k])
        i1 = i_in[k]

        k1_v, k1_i = deriv(dv, i_l, i0)
        k2_v, k2_i = deriv(dv + 0.5 * dt * k1_v, i_l + 0.5 * dt * k1_i, im)
        k3_v, k3_i = deriv(dv + 0.5 * dt * k2_v, i_l + 0.5 * dt * k2_i, im)
        k4_v, k4_i = deriv(dv + dt * k3_v, i_l + dt * k3_i, i1)

        dv += (dt / 6.0) * (k1_v + 2.0 * k2_v + 2.0 * k3_v + k4_v)
        i_l += (dt / 6.0) * (k1_i + 2.0 * k2_i + 2.0 * k3_i + k4_i)
        v[k] = v_rest + dv

    return v
