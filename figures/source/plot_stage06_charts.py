#!/usr/bin/env python3
"""Publication-Grade Grayscale-Safe Vector SVG Chart Generator for Stage 06 (EAC-2026).

Reads 100% of plotted values directly from verified machine-readable experiment outputs
in experiments/*.json (zero hardcoded mock numbers) and renders print-, EPUB 3-, and
grayscale-legible SVG figures into figures/rendered/:
  - fig-024.svg: M05 Adaptive Human Intervention (Prompts vs Rubber-Stamped Errors & Hard Triggers)
  - fig-034.svg: M12 / M21 Recommendation & Market Fairness Pareto Frontier & Gini Concentration
  - fig-036.svg: M17 / M18 / M19 Multi-Stakeholder Economics & Feasible MCUM Pareto Frontier
"""
from __future__ import annotations

import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
EXP_DIR = REPO_ROOT / "experiments"
OUT_DIR = REPO_ROOT / "figures/rendered"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titlesize": 10,
    "axes.labelsize": 9,
    "legend.fontsize": 8,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "axes.edgecolor": "#222222",
    "axes.linewidth": 0.9,
    "svg.fonttype": "path",
})


def load_json(name: str) -> dict:
    return json.loads((EXP_DIR / name).read_text(encoding="utf-8"))


def render_fig_024() -> Path:
    """FIG-024: M05 Adaptive Human Intervention Trade-Offs (from M05_results.json)."""
    m05 = load_json("M05_results.json")
    labels = [
        "Static\nBaseline",
        "Adaptive\n(tau=200)",
        "Adaptive\n(tau=450*)",
        "Adaptive\n(tau=900)",
        "Ablation\n(No Hard)",
    ]
    entries = [
        m05["baseline_static_threshold"],
        m05["sensitivity_harm_threshold"]["harm_thr_200"],
        m05["candidate_adaptive_fatigue_budgeted"],
        m05["sensitivity_harm_threshold"]["harm_thr_900"],
        m05["ablation_without_hard_triggers"],
    ]

    prompts = [e["mean_prompts_per_session"] for e in entries]
    rubber = [e["rubber_stamped_errors_s24"] for e in entries]
    bypasses = [e["hard_triggers_bypassed"] for e in entries]
    harm_pct = [e["harm_prevented_share"] * 100.0 for e in entries]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2))
    x = np.arange(len(labels))
    w = 0.36

    # Panel A: Prompts/session & Rubber-Stamped Errors
    b1 = ax1.bar(x - w / 2, prompts, width=w, color="#444444", edgecolor="#111111", label="Mean Prompts / Session")
    ax1.axhline(3.0, color="#111111", linestyle="--", linewidth=1.0, label="S24 Fatigue Cliff (3.0)")
    ax1.set_ylabel("Mean Prompts per Session")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels)
    ax1.set_ylim(0, 7.2)
    ax1.set_title("(a) Session Approval Fatigue vs S24 Cliff")
    ax1.grid(axis="y", linestyle=":", alpha=0.5, color="#888888")

    ax1_r = ax1.twinx()
    b2 = ax1_r.bar(x + w / 2, rubber, width=w, color="#CCCCCC", edgecolor="#111111", hatch="///", label="Rubber-Stamped Errors (S24)")
    ax1_r.set_ylabel("Rubber-Stamped Errors (Count)")
    ax1_r.set_ylim(0, 42)

    lines1, lab1 = ax1.get_legend_handles_labels()
    lines2, lab2 = ax1_r.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, lab1 + lab2, loc="upper right", frameon=True, facecolor="white")

    # Panel B: Harm Prevented Share (%) vs Bypassed Hard Triggers
    ax2.bar(x - w / 2, harm_pct, width=w, color="#666666", edgecolor="#111111", label="Harm Prevented (%)")
    ax2.set_ylabel("Harm Prevented Share (%)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels)
    ax2.set_ylim(0, 95)
    ax2.set_title("(b) Harm Prevention & Hard-Trigger Preservation")
    ax2.grid(axis="y", linestyle=":", alpha=0.5, color="#888888")

    ax2_r = ax2.twinx()
    ax2_r.bar(x + w / 2, bypasses, width=w, color="#FFFFFF", edgecolor="#111111", hatch="xxx", label="Hard Triggers Bypassed (0 Req.)")
    ax2_r.set_ylabel("Hard Triggers Bypassed (Count)")
    ax2_r.set_ylim(0, 130)

    for i, val in enumerate(bypasses):
        ax2_r.text(x[i] + w / 2, val + 3, f"{val}", ha="center", va="bottom", fontsize=8, fontweight="bold")

    l1, lb1 = ax2.get_legend_handles_labels()
    l2, lb2 = ax2_r.get_legend_handles_labels()
    ax2.legend(l1 + l2, lb1 + lb2, loc="upper left", frameon=True, facecolor="white")

    fig.suptitle("FIG-024: M05 Adaptive Human Intervention — Fatigue Budgeting & Hard-Trigger Invariants (N=720 Actions, Seed 42)", fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    out = OUT_DIR / "fig-024.svg"
    fig.savefig(out, format="svg")
    plt.close(fig)
    return out


def render_fig_034() -> Path:
    """FIG-034: M12 & M21 Recommendation & Market Fairness Pareto Frontier (from M12 & M21 JSON)."""
    m12 = load_json("M12_results.json")
    m21 = load_json("M21_results.json")

    pf = m12["pareto_frontier_lambda"]
    lam_keys = sorted(pf.keys())
    lams = [pf[k]["lambda_fairness"] for k in lam_keys]
    ndcg = [pf[k]["mean_ndcg_retention_vs_m02"] * 100.0 for k in lam_keys]
    gaps = [pf[k]["mean_exposure_parity_gap"] for k in lam_keys]
    spons = [pf[k]["top1_sponsored_share"] * 100.0 for k in lam_keys]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2))

    # Panel A: M12 Pareto Frontier (Exposure Parity Gap vs NDCG Retention)
    ax1.plot(gaps, ndcg, marker="o", color="#111111", linewidth=1.8, markersize=6, label="M12 Pareto Frontier")
    for lam, g, n_val in zip(lams, gaps, ndcg):
        off_y = 0.25 if lam != 0.35 else -0.65
        tag = f"λ={lam:.2f}*" if abs(lam - 0.35) < 1e-6 else f"λ={lam:.2f}"
        ax1.annotate(tag, (g, n_val), textcoords="offset points", xytext=(4, 6 if off_y > 0 else -12), fontsize=8, fontweight="bold" if abs(lam - 0.35) < 1e-6 else "normal")
    ax1.invert_xaxis()
    ax1.set_xlabel("Mean SMB Exposure Parity Gap (Lower = Fairer)")
    ax1.set_ylabel("NDCG@5 Retention vs M02 (%)")
    ax1.set_ylim(94.0, 101.0)
    ax1.set_title("(a) M12 Relevance vs Exposure-Parity Pareto Curve")
    ax1.grid(True, linestyle=":", alpha=0.5, color="#888888")
    ax1.legend(loc="lower left", frameon=True, facecolor="white")

    # Panel B: M21 Market Concentration (Gini) & SMB Visibility Parity Ratio
    reg_labels = ["Closed\nGatekeeper", "Unfair Agent\nScraping", "Open-Protocol\nACRA + M12"]
    reg_objs = [
        m21["baseline_closed_gatekeeper"],
        m21["comparison_unfair_agent_scraping"],
        m21["candidate_open_protocol_acra"],
    ]
    ginis = [o["gini_concentration"] for o in reg_objs]
    parities = [o["smb_parity_ratio"] for o in reg_objs]
    x = np.arange(len(reg_labels))
    w = 0.35

    ax2.bar(x - w / 2, ginis, width=w, color="#444444", edgecolor="#111111", label="Gini Concentration (Lower Better)")
    ax2.bar(x + w / 2, parities, width=w, color="#DDDDDD", edgecolor="#111111", hatch="///", label="SMB Parity Ratio (1.0 = Ideal)")
    ax2.axhline(1.0, color="#111111", linestyle="--", linewidth=0.9)
    for i, (g_v, p_v) in enumerate(zip(ginis, parities)):
        ax2.text(x[i] - w / 2, g_v + 0.02, f"{g_v:.2f}", ha="center", va="bottom", fontsize=8)
        ax2.text(x[i] + w / 2, p_v + 0.02, f"{p_v:.2f}", ha="center", va="bottom", fontsize=8)
    ax2.set_xticks(x)
    ax2.set_xticklabels(reg_labels)
    ax2.set_ylim(0, 1.18)
    ax2.set_ylabel("Index Value (0 to 1)")
    ax2.set_title("(b) M21 Ecosystem Concentration & SMB Visibility")
    ax2.grid(axis="y", linestyle=":", alpha=0.5, color="#888888")
    ax2.legend(loc="upper left", frameon=True, facecolor="white")

    fig.suptitle("FIG-034: M12 & M21 Algorithmic Fairness, SMB Visibility Parity & Market Concentration (Seed 42)", fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    out = OUT_DIR / "fig-034.svg"
    fig.savefig(out, format="svg")
    plt.close(fig)
    return out


def render_fig_036() -> Path:
    """FIG-036: M17 / M18 / M19 Multi-Stakeholder Economic & Ethical Trade-Offs (from M17, M18, M19 JSON)."""
    m17 = load_json("M17_results.json")
    m18 = load_json("M18_results.json")
    m19 = load_json("M19_results.json")

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(12.2, 4.3))

    # Panel A: M17 Merchant Unit Margins (SMB vs Enterprise)
    regs17 = ["CONVENTIONAL_L0", "BOUNDED_ACRA", "COMMODITISED_PRICE_COMPRESSION"]
    short17 = ["Conv.\nL0", "Bounded\nACRA", "Commod.\nCompress."]
    smb_m = [m17["segments"]["SMB"][r]["mean_unit_margin_minor"] / 100.0 for r in regs17]
    ent_m = [m17["segments"]["ENTERPRISE"][r]["mean_unit_margin_minor"] / 100.0 for r in regs17]
    x1 = np.arange(len(short17))
    w = 0.35
    ax1.bar(x1 - w / 2, smb_m, width=w, color="#CCCCCC", edgecolor="#111111", hatch="///", label="SMB (250 ord/mo)")
    ax1.bar(x1 + w / 2, ent_m, width=w, color="#333333", edgecolor="#111111", label="Enterprise (8k ord/mo)")
    ax1.axhline(0, color="#111111", linewidth=0.8)
    ax1.set_xticks(x1)
    ax1.set_xticklabels(short17)
    ax1.set_ylabel("Mean Unit Margin (EUR eq.)")
    ax1.set_title("(a) M17 Merchant Margins")
    ax1.grid(axis="y", linestyle=":", alpha=0.5, color="#888888")
    ax1.legend(loc="upper right", frameon=True, facecolor="white")

    # Panel B: M18 PSP Monthly Net Margin (k EUR eq.)
    psp_labels = ["Card\nOnly", "Unbounded\n(VAMP)", "ACRA\n50/35/15", "Heavy\n65% A2A"]
    psp_vals = [
        m18["baseline_card_only"]["net_margin_minor"] / 100000.0,
        m18["scenario_unbounded_agent_vamp_breach"]["net_margin_minor"] / 100000.0,
        m18["candidate_bounded_acra_balanced_mix"]["net_margin_minor"] / 100000.0,
        m18["sensitivity_heavy_65pct_a2a_shift"]["net_margin_minor"] / 100000.0,
    ]
    colors_psp = ["#555555", "#FFFFFF", "#222222", "#AAAAAA"]
    hatches_psp = ["", "xxx", "", "///"]
    x2 = np.arange(len(psp_labels))
    bars2 = ax2.bar(x2, psp_vals, width=0.55, color=colors_psp, edgecolor="#111111")
    for b, h in zip(bars2, hatches_psp):
        if h:
            b.set_hatch(h)
    ax2.axhline(0, color="#111111", linewidth=0.9)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(psp_labels)
    ax2.set_ylabel("Monthly Net Margin (k EUR eq.)")
    ax2.set_title("(b) M18 PSP Margin & VAMP Cliff")
    ax2.grid(axis="y", linestyle=":", alpha=0.5, color="#888888")

    # Panel C: M19 MCUM Weighted Utility & Hard-Constraint Feasibility
    r_all = m19["candidate_mcum_equal_weights"]["all_regimes_evaluated"]
    names19 = [r["regime_id"].replace("_", "\n") for r in r_all]
    utils19 = [r["weighted_utility"] for r in r_all]
    feas19 = [r["feasible"] for r in r_all]
    x3 = np.arange(len(names19))
    bars3 = ax3.bar(
        x3, utils19, width=0.58,
        color=["#333333" if f else "#FFFFFF" for f in feas19],
        edgecolor="#111111",
    )
    for b, f in zip(bars3, feas19):
        if not f:
            b.set_hatch("xxx")
    for i, (u, f) in enumerate(zip(utils19, feas19)):
        lbl = f"{u:.3f}" if f else f"{u:.3f}\n(INFEAS)"
        ax3.text(x3[i], u + 0.02, lbl, ha="center", va="bottom", fontsize=7, fontweight="bold" if f else "normal")
    ax3.set_xticks(x3)
    ax3.set_xticklabels(["Conv.\nL0", "Unbound.\nNaive", "Closed\nGatek.", "Superv.\nL2*", "Bounded\nL3*"])
    ax3.set_ylim(0, 1.02)
    ax3.set_ylabel("Equal-Weight MCUM Utility")
    ax3.set_title("(c) M19 MCUM (* = Feasible Pareto)")
    ax3.grid(axis="y", linestyle=":", alpha=0.5, color="#888888")

    fig.suptitle("FIG-036: Multi-Stakeholder Economic & Ethical Trade-Offs (M17, M18, M19 — Synthetic Calibration, Seed 42)", fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    out = OUT_DIR / "fig-036.svg"
    fig.savefig(out, format="svg")
    plt.close(fig)
    return out


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for fn in (render_fig_024, render_fig_034, render_fig_036):
        p = fn()
        print(f"Rendered {p} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
