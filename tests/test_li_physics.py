"""Physics, numerical accuracy, Bode/RLC, netlist, and hygiene tests for leaky-integrator-stm-circuit."""

from pathlib import Path
import sys
import tempfile

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
SIM_DIR = REPO_ROOT / "sim"
if str(SIM_DIR) not in sys.path:
    sys.path.insert(0, str(SIM_DIR))

import generate_figures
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


def test_rc_step_and_pulse_match_closed_form():
    r_m, c_m, v_rest = 20e3, 1e-6, -0.070
    tau = r_m * c_m
    t = np.linspace(0.0, 0.200, 4001)

    # Step response: V(t) = V_rest + I*R*(1 - exp(-(t-t0)/tau))
    i_step = np.where(t >= 0.020, 1.5e-6, 0.0)
    v_step = simulate_rc_li(t, i_step, r_m=r_m, c_m=c_m, v_rest=v_rest)
    v_end_expected = v_rest + 1.5e-6 * r_m * (1.0 - np.exp(-0.180 / tau))
    assert np.isclose(v_step[-1], v_end_expected, atol=5e-5)

    # 20 ms pulse (1 * tau): peak should be -70 + 30*(1 - 1/e) = -51.0364 mV
    i_pulse = np.where((t >= 0.020) & (t <= 0.040), 1.5e-6, 0.0)
    v_pulse = simulate_rc_li(t, i_pulse, r_m=r_m, c_m=c_m, v_rest=v_rest)
    v_peak_expected = v_rest + 30e-3 * (1.0 - np.exp(-1.0))
    assert np.isclose(np.max(v_pulse), v_peak_expected, atol=1e-4)


def test_memory_duration_analytical_vs_measured():
    r_m, c_m, v_rest = 20e3, 1e-6, -0.070
    tau = r_m * c_m
    t = np.linspace(0.0, 0.200, 8001)
    i_pulse = np.where((t >= 0.020) & (t <= 0.040), 1.5e-6, 0.0)
    v = simulate_rc_li(t, i_pulse, r_m=r_m, c_m=c_m, v_rest=v_rest)
    v_th = -0.062

    idx_off = int(np.searchsorted(t, 0.040))
    t_mem_analytic = memory_duration_analytical(v[idx_off], v_th=v_th, v_rest=v_rest, tau=tau)
    t_mem_measured = measure_memory_duration(t, v, t_off=0.040, v_th=v_th)
    assert abs(t_mem_analytic - t_mem_measured) < 2e-4
    assert t_mem_measured > 0.015


def test_switched_capacitor_increases_retention_across_regimes():
    t = np.linspace(0.0, 1.200, 12001)
    phase = np.mod(t - 0.020, 0.200)
    i_in = np.where((t >= 0.020) & (phase <= 0.100), 2.0e-6, 0.0)
    s1_on = t >= 0.400
    s2_on = (t < 0.400) | (t >= 0.800)

    v = simulate_switched_cap_li(t, i_in, s1_on, s2_on, r_m=20e3, c1=2e-6, c2=1e-6, v_rest=-0.070)
    # Trough after 80 ms decay (at 200ms, 600ms, 1000ms): higher tau keeps voltage higher above -70 mV
    v_r1_trough = v[int(np.searchsorted(t, 0.200))]
    v_r2_trough = v[int(np.searchsorted(t, 0.600))]
    v_r3_trough = v[int(np.searchsorted(t, 1.000))]
    assert v_r1_trough < v_r2_trough < v_r3_trough


def test_rc_bode_dc_gain_cutoff_and_phase():
    r_m, c_m = 20e3, 1e-6
    f_c_expected = 1.0 / (2.0 * np.pi * r_m * c_m)
    freqs = np.array([1e-3, f_c_expected, 10.0 * f_c_expected, 100.0 * f_c_expected])
    mag_db, phase_deg, f_c = rc_bode(freqs, r_m=r_m, c_m=c_m)

    assert np.isclose(f_c, f_c_expected, rtol=1e-9)
    dc_db = 20.0 * np.log10(r_m)
    assert np.isclose(mag_db[0], dc_db, atol=1e-3)
    assert np.isclose(mag_db[1], dc_db - 3.0103, atol=1e-3)
    assert np.isclose(phase_deg[1], -45.0, atol=1e-3)
    # Roll-off between 10*fc and 100*fc approaches -20 dB/decade
    slope = mag_db[3] - mag_db[2]
    assert -20.1 < slope < -19.8


def test_rlc_damping_and_resonance():
    c_m, l_h = 1e-6, 100.0
    p_over = rlc_parallel_params(2e3, l_h, c_m)
    p_crit = rlc_parallel_params(5e3, l_h, c_m)
    p_under = rlc_parallel_params(25e3, l_h, c_m)

    assert p_over["zeta"] > 1.0
    assert np.isclose(p_crit["zeta"], 1.0, atol=1e-9)
    assert p_under["zeta"] < 1.0 and np.isclose(p_under["Q"], 2.5, atol=1e-9)

    freqs = np.array([p_under["f_0"]])
    mag_db, phase_deg = rlc_parallel_bode(freqs, 25e3, l_h, c_m)
    assert np.isclose(mag_db[0], 20.0 * np.log10(25e3), atol=1e-3)
    assert np.isclose(phase_deg[0], 0.0, atol=1e-3)

    # Underdamped step response should undershoot below V_rest
    t = np.linspace(0.0, 0.160, 4001)
    i_step = np.where(t >= 0.005, 1.0e-6, 0.0)
    v_under = simulate_rlc_parallel_step(t, i_step, 25e3, l_h, c_m, v_rest=-0.070)
    assert np.min(v_under) < -0.071


def test_figures_regenerate_and_repo_hygiene():
    with tempfile.TemporaryDirectory() as tmp:
        generate_figures.main(tmp)
        for name in (
            "fig0_circuit_biology_map.png",
            "fig1_four_stimuli_response.png",
            "fig2_memory_duration_recall.png",
            "fig3_switched_cap_plasticity.png",
            "fig4_bode_rc_sweep.png",
            "fig5_rlc_damping_bode.png",
        ):
            assert (Path(tmp) / name).is_file()

    # Check required LTspice schematics, slides, and zero em dashes / interview text in public docs
    for rel in (
        "LICENSE",
        "README.md",
        "docs/TECHNICAL_ANALYSIS.md",
        "ltspice/li_four_stimuli.asc",
        "ltspice/li_switched_cap_plasticity.asc",
        "ltspice/li_ac_bode.asc",
        "ltspice/li_rlc_resonance.asc",
        "presentation/leaky_integrator_stm_slides.pptx",
        "presentation/leaky_integrator_stm_slides.pdf",
    ):
        p = REPO_ROOT / rel
        assert p.is_file() and p.stat().st_size > 0, f"Missing or empty: {rel}"

    for md in (REPO_ROOT / "README.md", REPO_ROOT / "docs" / "TECHNICAL_ANALYSIS.md"):
        txt = md.read_text(encoding="utf-8")
        assert "\u2014" not in txt, f"Found em dash in {md.name}"
        assert "interview" not in txt.lower(), f"Public doc {md.name} should not contain interview prep text"
        for pii in ("IMT2024", "BT2024", "@iiitb.ac.in"):
            assert pii not in txt, f"Found PII token {pii} in {md.name}"
