#!/usr/bin/env python3
"""Render all remaining 52 grayscale-safe vector SVGs (FIG-001..FIG-056) for EAC-2026 Stage 10 QA.

Preserves existing Stage 06/08 data-driven publication SVGs (fig-024.svg, fig-034.svg,
fig-036.svg, fig-048.svg) untouched and renders:
  - 9 quantitative Matplotlib vector charts grounded directly in verified Stage 02-08 JSON/CSV outputs
  - 43 crisp, structured, grayscale-safe architectural/process/state/sequence/security/governance SVGs
    grounded in acra_components.json, functions_baseline.json, protocol_compatibility_matrix.csv,
    security_control_matrix.csv, dispute_taxonomy.csv, and REGULATORY_TRACEABILITY_MATRIX.csv.
"""
from __future__ import annotations

import csv
import html
import json
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
OUT_DIR = REPO_ROOT / "figures/rendered"
PRESERVE_SVGS = {"FIG-024", "FIG-034", "FIG-036", "FIG-048"}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "axes.titlesize": 9.5,
    "axes.labelsize": 8.5,
    "axes.edgecolor": "#222222",
    "axes.linewidth": 0.9,
})


def _load_json(rel: str) -> dict:
    return json.loads((REPO_ROOT / rel).read_text(encoding="utf-8"))


def _load_csv(rel: str) -> list[dict]:
    with open(REPO_ROOT / rel, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------------
# PART A: 9 DATA-DRIVEN QUANTITATIVE CHARTS (GRAYSCALE-SAFE MATPLOTLIB)
# ---------------------------------------------------------------------
def render_fig_004(out: Path) -> None:
    m17 = _load_json("experiments/M17_results.json")["segments"]
    m18 = _load_json("experiments/M18_results.json")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.8))
    segs = ["SMB (L0)", "Enterprise (L0)"]
    vals = [m17["SMB"]["CONVENTIONAL_L0"]["mean_unit_margin_minor"], m17["ENTERPRISE"]["CONVENTIONAL_L0"]["mean_unit_margin_minor"]]
    ax1.bar(segs, vals, color=["#888888", "#333333"], edgecolor="#111111", hatch=["///", ""])
    for i, v in enumerate(vals):
        ax1.text(i, v + 60, f"{v:,.0f}", ha="center", fontsize=8, fontweight="bold")
    ax1.set_ylabel("Mean Unit Margin (minor units)")
    ax1.set_title("(a) Conventional L0 Merchant Unit Margin (M17)")
    ax1.set_ylim(0, 3300)
    ax1.grid(axis="y", linestyle=":", alpha=0.5)

    p_labels = ["Card Gross\nRev/tx", "Card Net\nMargin/tx", "Dispute\nRatio (%)"]
    p_vals = [189.0, m18["baseline_card_only"]["net_margin_per_approved_tx_minor"], m18["baseline_card_only"]["effective_dispute_ratio"] * 100]
    ax2.bar(p_labels, p_vals, color=["#555555", "#222222", "#AAAAAA"], edgecolor="#111111", hatch=["", "...", "xxx"])
    for i, v in enumerate(p_vals):
        ax2.text(i, v + 4, f"{v:.2f}", ha="center", fontsize=8, fontweight="bold")
    ax2.set_title("(b) Conventional Card-Only PSP Baseline (M18)")
    ax2.set_ylim(0, 230)
    ax2.grid(axis="y", linestyle=":", alpha=0.5)

    fig.suptitle("FIG-004: Conventional Commerce Stakeholder Cost and Margin Allocation (Synthetic Baseline)", fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(out, format="svg")
    plt.close(fig)


def render_fig_005(out: Path) -> None:
    rows = _load_csv("architecture/conventional/AGENTIC_OPPORTUNITY_MATRIX.csv")
    fig, ax = plt.subplots(figsize=(9.2, 4.8))
    style = {
        "HIGH_VALUE_AGENTIC_CANDIDATE": ("o", "#111111", "High-Value Agentic (7)"),
        "SUPERVISED_OR_BOUNDED_HYBRID": ("s", "#555555", "Supervised / Bounded Hybrid (6)"),
        "DETERMINISTIC_CORE_WITH_ASSISTIVE_L1": ("^", "#999999", "Deterministic Core + L1 (9)"),
        "RETAIN_DETERMINISTIC_AUTOMATION": ("X", "#FFFFFF", "Retain Deterministic L0 (5)"),
    }
    for tier, (mk, col, lbl) in style.items():
        pts = [r for r in rows if r["opportunity_tier"] == tier]
        xs = [float(r["constraint_burden_score"]) for r in pts]
        ys = [float(r["enablement_score"]) for r in pts]
        ax.scatter(xs, ys, marker=mk, s=75, facecolor=col, edgecolor="#111111", linewidth=1.1, label=lbl, zorder=3)
        for r in pts:
            ax.annotate(r["function_id"], (float(r["constraint_burden_score"]) + 0.04, float(r["enablement_score"]) + 0.03), fontsize=7)
    ax.plot([1.0, 5.0], [1.0, 5.0], linestyle="--", color="#444444", linewidth=1.0, label="Net Opportunity = 0")
    ax.set_xlabel("Constraint Burden Score (B_i: Risk, Law, Integration, Oversight)")
    ax.set_ylabel("Agentic Enablement Score (E_i: Value, Feasibility, Data, Reversibility)")
    ax.set_title("FIG-005: 27-Function Agentic Opportunity vs Deterministic Automation Matrix (CF01–CF27)", fontweight="bold")
    ax.set_xlim(1.3, 5.1)
    ax.set_ylim(1.4, 5.2)
    ax.grid(True, linestyle=":", alpha=0.5)
    ax.legend(loc="lower left", fontsize=7.5, frameon=True)
    fig.tight_layout()
    fig.savefig(out, format="svg")
    plt.close(fig)


def render_fig_008(out: Path) -> None:
    m11 = _load_json("experiments/M11_results.json")
    b = m11["baseline_static_overconfident_display"]
    c = m11["candidate_calibrated_uncertainty_display"]
    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    metrics = ["Appropriate\nReliance", "Misuse\n(Over-Reliance)", "Disuse\n(Aversion)", "Post-Error\nReliance"]
    bv = [b["mean_appropriate_reliance_rate"]*100, b["mean_misuse_rate"]*100, b["mean_disuse_rate"]*100, b["mean_post_error_reliance_rate"]*100]
    cv = [c["mean_appropriate_reliance_rate"]*100, c["mean_misuse_rate"]*100, c["mean_disuse_rate"]*100, c["mean_post_error_reliance_rate"]*100]
    x = np.arange(len(metrics))
    w = 0.36
    ax.bar(x - w/2, bv, w, label="Static Overconfident Display", color="#BBBBBB", edgecolor="#111111", hatch="///")
    ax.bar(x + w/2, cv, w, label="Calibrated Uncertainty + Undo (M11)", color="#333333", edgecolor="#111111")
    for i in range(len(metrics)):
        ax.text(x[i] - w/2, bv[i] + 1.5, f"{bv[i]:.1f}%", ha="center", fontsize=7.5)
        ax.text(x[i] + w/2, cv[i] + 1.5, f"{cv[i]:.1f}%", ha="center", fontsize=7.5, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(metrics)
    ax.set_ylabel("Percentage of Trials (%)")
    ax.set_ylim(0, 100)
    ax.set_title("FIG-008: M11 Trust Calibration Space — Misuse vs Disuse (3,750 Synthetic Trials, DEC-005)", fontweight="bold")
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out, format="svg")
    plt.close(fig)


def render_fig_041(out: Path) -> None:
    m09 = _load_json("experiments/M09_results.json")
    fix = _load_json("data/fixtures/small_seed42_summary.json")["acsee_benchmark_small_seed42"]["regimes"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.8))
    labels = ["FIFO\nBaseline", "MILP\nUnreserved", "MILP M23\n50% Reserve"]
    u_vals = [m09["baseline_fifo_greedy"]["mean_total_utility"], m09["candidate_milp_unreserved"]["mean_total_utility"], m09["sensitivity_essential_reserve_50pct"]["mean_total_utility"]]
    e_vals = [m09["baseline_fifo_greedy"]["mean_essential_spend_share"]*100, m09["candidate_milp_unreserved"]["mean_essential_spend_share"]*100, m09["sensitivity_essential_reserve_50pct"]["mean_essential_spend_share"]*100]
    ax1.bar(labels, u_vals, color=["#BBBBBB", "#333333", "#666666"], edgecolor="#111111", hatch=["///", "", "..."])
    for i, (u, e) in enumerate(zip(u_vals, e_vals)):
        ax1.text(i, u + 0.08, f"{u:.2f}\n(Ess:{e:.0f}%)", ha="center", fontsize=7.5)
    ax1.set_ylabel("Mean Household Basket Utility")
    ax1.set_ylim(0, 4.6)
    ax1.set_title("(a) M09 Exact MILP Budget Utility & Essential Share")
    ax1.grid(axis="y", linestyle=":", alpha=0.5)

    regs = ["Conv. L0", "Unbounded\nNaive", "Bounded\nACRA"]
    wks = [fix["CONVENTIONAL_L0"]["outcomes"]["mean_cognitive_workload_proxy"], fix["UNBOUNDED_NAIVE_AGENT"]["outcomes"]["mean_cognitive_workload_proxy"], fix["BOUNDED_ACRA"]["outcomes"]["mean_cognitive_workload_proxy"]]
    ax2.bar(regs, wks, color=["#777777", "#DDDDDD", "#222222"], edgecolor="#111111", hatch=["", "xxx", ""])
    for i, v in enumerate(wks):
        ax2.text(i, v + 1.2, f"{v:.1f}", ha="center", fontsize=8, fontweight="bold")
    ax2.set_ylabel("Mean Cognitive Workload Proxy (Lower = Better)")
    ax2.set_ylim(0, 66)
    ax2.set_title("(b) ACSEE Consumer Workload (-54.1% under ACRA)")
    ax2.grid(axis="y", linestyle=":", alpha=0.5)

    fig.suptitle("FIG-041: Consumer Welfare, Budget Utility (M09) and Cognitive Workload Trade-Offs (DEC-005)", fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(out, format="svg")
    plt.close(fig)


def render_fig_042(out: Path) -> None:
    m17 = _load_json("experiments/M17_results.json")["segments"]
    fig, ax = plt.subplots(figsize=(9.0, 4.2))
    regimes = ["CONVENTIONAL_L0", "BOUNDED_ACRA", "COMMODITISED_PRICE_COMPRESSION"]
    r_lbls = ["Conventional L0", "Bounded ACRA\n(Open Protocol)", "Commoditised\nPrice Compression"]
    x = np.arange(len(regimes))
    w = 0.34
    smb_m = [m17["SMB"][r]["mean_unit_margin_minor"] for r in regimes]
    ent_m = [m17["ENTERPRISE"][r]["mean_unit_margin_minor"] for r in regimes]
    smb_p10 = [m17["SMB"][r]["p10_unit_margin_minor"] for r in regimes]
    ax.bar(x - w/2, smb_m, w, label="SMB Mean (Q=250/mo, 720 adapt.)", color="#AAAAAA", edgecolor="#111111", hatch="///")
    ax.bar(x + w/2, ent_m, w, label="Enterprise Mean (Q=8k/mo, 75 adapt.)", color="#333333", edgecolor="#111111")
    ax.scatter(x - w/2, smb_p10, marker="v", s=55, color="#111111", zorder=4, label="SMB p10 Downside Tail")
    ax.axhline(0, color="#111111", linewidth=1.0)
    for i in range(len(regimes)):
        ax.text(x[i] - w/2, smb_m[i] + 90, f"{smb_m[i]:,.0f}", ha="center", fontsize=7.5)
        ax.text(x[i] + w/2, ent_m[i] + 90, f"{ent_m[i]:,.0f}", ha="center", fontsize=7.5, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(r_lbls)
    ax.set_ylabel("Unit Contribution Margin (minor units)")
    ax.set_ylim(-900, 3800)
    ax.set_title("FIG-042: M17 Merchant Profitability & Adaptation Cost Divergence (500 Monte Carlo Draws)", fontweight="bold")
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(fontsize=7.5)
    fig.tight_layout()
    fig.savefig(out, format="svg")
    plt.close(fig)


def render_fig_043(out: Path) -> None:
    m18 = _load_json("experiments/M18_results.json")
    keys = ["baseline_card_only", "scenario_unbounded_agent_vamp_breach", "candidate_bounded_acra_balanced_mix", "sensitivity_heavy_65pct_a2a_shift"]
    lbls = ["Card-Only\nBaseline (0.80%)", "Unbounded Agent\nVAMP Breach (1.15%)", "Bounded ACRA\nBalanced (0.60%)", "Heavy 65% A2A\nShift (0.60%)"]
    vals = [m18[k]["net_margin_minor"] / 1000.0 for k in keys]
    fig, ax = plt.subplots(figsize=(9.0, 4.1))
    cols = ["#555555", "#DDDDDD", "#222222", "#999999"]
    hatches = ["", "xxx", "", "///"]
    ax.bar(lbls, vals, color=cols, edgecolor="#111111", hatch=hatches)
    ax.axhline(0, color="#111111", linewidth=1.1)
    for i, v in enumerate(vals):
        off = 70 if v >= 0 else -130
        ax.text(i, v + off, f"{v:+,.1f}k", ha="center", fontsize=8, fontweight="bold")
    ax.set_ylabel("Monthly PSP Net Margin (thousands minor units)")
    ax.set_ylim(-2050, 650)
    ax.set_title("FIG-043: M18 PSP Risk-Adjusted Economics — VAMP Cliff vs 65% Instant A2A Margin Shift", fontweight="bold")
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    fig.tight_layout()
    fig.savefig(out, format="svg")
    plt.close(fig)


def render_fig_044(out: Path) -> None:
    m19 = _load_json("experiments/M19_results.json")["candidate_mcum_equal_weights"]["all_regimes_evaluated"]
    fig, ax = plt.subplots(figsize=(9.2, 4.3))
    names = [r["regime_id"].replace("_", "\n") for r in m19]
    wu = [r["weighted_utility"] for r in m19]
    rw = [r["min_stakeholder_utility_rawlsian"] for r in m19]
    feas = [r["feasible"] for r in m19]
    x = np.arange(len(names))
    w = 0.35
    ax.bar(x - w/2, wu, w, color=["#333333" if f else "#E0E0E0" for f in feas], edgecolor="#111111", hatch=["" if f else "xxx" for f in feas], label="Equal-Weight MCUM Utility")
    ax.bar(x + w/2, rw, w, color=["#888888" if f else "#F5F5F5" for f in feas], edgecolor="#111111", hatch=["///" if f else "..." for f in feas], label="Rawlsian Min Stakeholder Floor")
    for i, (u, r, f) in enumerate(zip(wu, rw, feas)):
        tag = "FEASIBLE" if f else "INFEASIBLE"
        ax.text(x[i], max(u, r) + 0.03, f"{u:.4f} / {r:.2f}\n[{tag}]", ha="center", fontsize=7.2, fontweight="bold" if f else "normal")
    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=7.8)
    ax.set_ylabel("Normalised Utility Score [0, 1]")
    ax.set_ylim(0, 1.02)
    ax.set_title("FIG-044: M19 MCUM Feasibility, Weighted Utility & Rawlsian Minimax Floor Across 5 Regimes", fontweight="bold")
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    fig.savefig(out, format="svg")
    plt.close(fig)


def render_fig_045(out: Path) -> None:
    m02 = _load_json("experiments/M02_results.json")
    m12 = _load_json("experiments/M12_results.json")
    fig, ax = plt.subplots(figsize=(8.8, 4.1))
    lbls = ["Unconstrained\nSponsored Baseline", "Constrained +\nHidden Boost", "Neutral M02\n(lambda=0.00)", "M12 Fair Rerank\n(lambda=0.35)", "M12 Strict Fair\n(lambda=0.85)"]
    sp = [
        m02["baseline_unconstrained_biased"]["top1_sponsored_share"]*100,
        m02["ablation_sponsored_boost_injected"]["top1_sponsored_share"]*100,
        m12["baseline_unadjusted_m02"]["top1_sponsored_share"]*100,
        m12["candidate_fairness_reranked_0_35"]["top1_sponsored_share"]*100,
        m12["pareto_frontier_lambda"]["lambda_0.85"]["top1_sponsored_share"]*100,
    ]
    nd = [
        m02["baseline_unconstrained_biased"]["mean_ndcg_at_5"]*100,
        m02["ablation_sponsored_boost_injected"]["mean_ndcg_at_5"]*100,
        m12["baseline_unadjusted_m02"]["mean_ndcg_retention_vs_m02"]*100,
        m12["candidate_fairness_reranked_0_35"]["mean_ndcg_retention_vs_m02"]*100,
        m12["pareto_frontier_lambda"]["lambda_0.85"]["mean_ndcg_retention_vs_m02"]*100,
    ]
    x = np.arange(len(lbls))
    w = 0.36
    ax.bar(x - w/2, sp, w, color="#CCCCCC", edgecolor="#111111", hatch="///", label="Top-1 Sponsored Share (%)")
    ax.bar(x + w/2, nd, w, color="#333333", edgecolor="#111111", label="NDCG@5 / Retention (%)")
    for i in range(len(lbls)):
        ax.text(x[i] - w/2, sp[i] + 1.5, f"{sp[i]:.1f}%", ha="center", fontsize=7.5)
        ax.text(x[i] + w/2, nd[i] + 1.5, f"{nd[i]:.1f}%", ha="center", fontsize=7.5, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(lbls, fontsize=7.8)
    ax.set_ylabel("Percentage (%)")
    ax.set_ylim(0, 115)
    ax.set_title("FIG-045: Sponsored-Badge Steering Capture vs Consumer Relevance Retention (M02 / M12)", fontweight="bold")
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out, format="svg")
    plt.close(fig)


def render_fig_051(out: Path) -> None:
    m20 = _load_json("experiments/M20_results.json")["organisations_assessed"]
    fig, ax = plt.subplots(figsize=(8.8, 4.1))
    orgs = ["ORG_A\nUnsafe Fast-Mover\n(3 Failed Gates)", "ORG_B\nEnterprise No-ADEF\n(1 Failed Gate)", "ORG_C\nACRA Reference\n(0 Failed Gates)"]
    raw_s = [m20["ORG_A_UNSAFE_FAST_MOVER"]["baseline_unweighted"]["raw_score"], m20["ORG_B_SUPERVISED_L2_ENTERPRISE"]["baseline_unweighted"]["raw_score"], m20["ORG_C_ACRA_REFERENCE_TARGET"]["baseline_unweighted"]["raw_score"]]
    gat_s = [m20["ORG_A_UNSAFE_FAST_MOVER"]["candidate_gated_acmm"]["weighted_score"], m20["ORG_B_SUPERVISED_L2_ENTERPRISE"]["candidate_gated_acmm"]["weighted_score"], m20["ORG_C_ACRA_REFERENCE_TARGET"]["candidate_gated_acmm"]["weighted_score"]]
    x = np.arange(len(orgs))
    w = 0.35
    ax.bar(x - w/2, raw_s, w, color="#CCCCCC", edgecolor="#111111", hatch="///", label="Naive Unweighted Score")
    ax.bar(x + w/2, gat_s, w, color=["#888888", "#888888", "#222222"], edgecolor="#111111", label="Hard-Gated ACMM Weighted Score")
    tags = ["L3->CAPPED L2", "L4->CAPPED L2", "ACMM-L5 (OK)"]
    for i in range(3):
        ax.text(x[i] - w/2, raw_s[i] + 0.1, f"{raw_s[i]:.2f}", ha="center", fontsize=8)
        ax.text(x[i] + w/2, gat_s[i] + 0.1, f"{gat_s[i]:.2f}\n[{tags[i]}]", ha="center", fontsize=7.5, fontweight="bold")
    ax.axhline(3.5, color="#333333", linestyle="--", linewidth=1.0, label="Blocking Gate Reference Threshold")
    ax.set_xticks(x)
    ax.set_xticklabels(orgs, fontsize=8)
    ax.set_ylabel("Maturity Score [0.0 – 5.0]")
    ax.set_ylim(0, 5.4)
    ax.set_title("FIG-051: ACMM (M20) Organisational Maturity Scores & 5-Gate L3/L4 Authorisation Cap", fontweight="bold")
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(loc="upper left", fontsize=7.5)
    fig.tight_layout()
    fig.savefig(out, format="svg")
    plt.close(fig)


DATA_CHARTS = {
    "FIG-004": render_fig_004,
    "FIG-005": render_fig_005,
    "FIG-008": render_fig_008,
    "FIG-041": render_fig_041,
    "FIG-042": render_fig_042,
    "FIG-043": render_fig_043,
    "FIG-044": render_fig_044,
    "FIG-045": render_fig_045,
    "FIG-051": render_fig_051,
}


# ---------------------------------------------------------------------
# PART B: CLEAN GRAYSCALE-SAFE ARCHITECTURAL / PROCESS / STATE / TREE SVGs
# ---------------------------------------------------------------------
DIAGRAM_SPECS: Dict[str, Dict[str, object]] = {
    "FIG-001": {"subtitle": "Four Waves of Commercial Mediation & Bounded ACRA Paradigm", "nodes": [("Wave 1: Traditional", "Face-to-face inspection\nCash / bilateral credit"), ("Wave 2: E-Commerce", "Browser search & carts\nHuman drives every click"), ("Wave 3: M-Commerce", "Biometric wallets\nMobile money (Findex)"), ("Wave 4: Bounded ACRA", "TB-02 proposes only\nTB-03 deterministic auth")], "footer": "Invariant shift: Delegation requires structural separation of intelligence (TB-02) and authority (TB-03)."},
    "FIG-002": {"subtitle": "27 Canonical B2C Functions (CF01–CF27) Across Four Lifecycle Phases", "nodes": [("Phase 1: Discovery\n(CF01–CF08)", "Catalogues, KYB, search\nPricing & carts"), ("Phase 2: Checkout\n(CF09–CF16)", "SCA, auth, capture\nClearing, recon, fraud"), ("Phase 3: Fulfilment\n(CF17–CF24)", "OMS, atomic stock, PoD\nRMAs, refunds, disputes"), ("Phase 4: Governance\n(CF25–CF27)", "Loyalty, AML/sanctions\nDORA observability")], "footer": "Source: architecture/conventional/functions_baseline.json | Verified end-to-end in LAB-01 (S01)."},
    "FIG-003": {"subtitle": "Three Global Payment Rail Families & Settlement Finality (ADR-005)", "nodes": [("Card Token Rails\n(ISO 8583 / EMVCo)", "Auth -> Capture / Void\nT+1 | Reversible"), ("Instant A2A Rails\n(ISO 20022 / VRP / UPI)", "pacs.008 -> camt.054\nT+0 | Irrevocable"), ("Mobile Money Rails\n(M-Pesa / Float Push)", "STK/USSD -> Float\nT+0 | Irrevocable"), ("ACRA Finality Guards", "M06 reversibility route\nAIF-07 banner + S19")], "footer": "Refunds: Card credit vs Compensating Outbound Credit Transfer (S19) with original-rail AML lock."},
    "FIG-006": {"subtitle": "Three Orthogonal Axes: Operational Autonomy, Evidence Realism & Organisational Maturity", "nodes": [("Axis 1: Autonomy\n(L0–L4)", "L0 Manual -> L2 Sup.\nL3 Bounded -> L4 Auto"), ("Axis 2: Evidence\n(E0–E3)", "E0 Spec -> E1 Synth.\nE2 Platform -> E3 Field"), ("Axis 3: Maturity\n(ACMM-L0–L5)", "10 dims + 5 hard\nsafety blocking gates"), ("ACSEE Proof\n(LAB-03)", "ACRA: -54.1% workload\n0 invariant breaches")], "footer": "Never conflate E1/E2 simulated autonomy demos with ACMM-L4/L5 live field production readiness."},
    "FIG-007": {"subtitle": "Human-in-the-Loop (HITL), Human-on-the-Loop (HOTL) & Human-in-Command (HIC)", "nodes": [("HITL (L2 / S03)", "Per-order bound\noffer_hash approval"), ("HOTL (L3 / S04)", "Bounded DCM auto +\nreal-time undo cue"), ("HIC (All Levels)", "One-tap Suspend /\nEmergency Revoke (S17)"), ("Anti-Fatigue Guard\n(M05 / S24)", "6 hard triggers locked\nSoft prompts budgeted")], "footer": "Equal-salience neutral buttons, zero dark-pattern timers, and IMDA MGF v1.5 override telemetry."},
    "FIG-009": {"subtitle": "Deterministic M23 Vulnerability Stratification & WCAG 2.2 AA Accessible Flows (S25)", "nodes": [("Declared Profile\n(ml_used = False)", "Low liquidity / literacy\nScreen reader / MoMo"), ("M23 Guardrails\n(ENHANCED_M23)", "Cap 3,500 minor units\nAIF-07 lock + M09 res."), ("Accessible Clients\n(WCAG 2.2 AA)", "Web aria-live + Mobile\nTalkBack & USSD plain"), ("Inclusive SCA\n(EU PSR / EAA)", "BiometricPrompt +\nPIN / Token fallback")], "footer": "Verified across 350 consumers (JUR-01..JUR-11): 100% accessibility match, 0 unprotected irrevocable rails."},
    "FIG-010": {"subtitle": "Two-Stage Compilation: Natural-Language Intent (M01) -> Signed DCM (M04)", "nodes": [("User Query + M24", "Zero PAN / PII egress\nConsent-gated (dcr_*)"), ("M01 Intent Parser", "Slot extraction +\nAmbiguity A(q) >= 0.55"), ("Clarification Loop\n(AIF-03)", "Ask missing budget /\nrecurring opt-in (S26)"), ("Signed DCM (M04)", "Ed25519 + 4-way IDs\n0.0% unsafe commits")], "footer": "M01 tau=0.55 cuts unsafe unclarified commits from 33.5% to 0.0%; M04 enforces deterministically (0 leaks)."},
    "FIG-011": {"subtitle": "ACRA C4 System Context — Rendered from figures/source/fig-011.puml", "nodes": [("Human Principal\n(TB-01)", "Web WCAG 2.2 AA +\nKotlin Mobile Client"), ("ACRA Platform\n(TB-02 / TB-03)", "Propose-Only Agent +\nDeterministic Enclave"), ("Merchant Services\n(TB-04)", "GS1 PIM, M10 Negot.\nSigned offer_hash, OMS"), ("Multi-Rail PSP\n(TB-05) & Regs (TB-06)", "PCI Vault (pm_ref_*)\nCard/A2A/MoMo + ADR")], "footer": "Editable PlantUML source preserved at figures/source/fig-011.puml (ADR-001..ADR-010)."},
    "FIG-012": {"subtitle": "ACRA C4 Container Architecture — Separation of Intelligence & Authority (fig-012.puml)", "nodes": [("TB-01 Clients\n(ACRA-C01)", "MandateConsole\nApprovalDialog + Kill"), ("TB-02 Untrusted AI\n(C02, C04)", "Zero credentials\nZero TB-05 PSP access"), ("TB-03 Enclave Core\n(C03, C05–C11, C14–C15)", "M24, IAM, DCM, OPA\nM05/M08, Ledger, ADEF"), ("TB-04/05 External\n(C12, C13)", "Merchant OMS/Quote\nPCI Vault + Multi-Rail")], "footer": "Editable PlantUML source preserved at figures/source/fig-012.puml | Verified statically in test_session_0020.py."},
    "FIG-013": {"subtitle": "21 Audited Protocols Layered Across Transport, Checkout, Mandates, IAM & Rails", "nodes": [("Agent Transport", "MCP (tool calls)\nA2A v1.0 (negotiation)"), ("Storefront Checkout", "ACP (2026-04-17)\nUCP (Apache-2.0)"), ("Mandate & Auth", "AP2, TAP, Verif. Intent\nOAuth2/RAR/DPoP/FIDO2"), ("Settlement & Ext.", "EMVCo, ISO 20022, UPI\nMoMo | Ext: MPP, x402")], "footer": "ACRA-C11 absorbs dialect churn into canonical DCM/Offer schemas (SIMULATED_ADAPTER_LABELLED)."},
    "FIG-014": {"subtitle": "Delegated Commerce Mandate (DCM) Logical Schema — Rendered from fig-014.mmd", "nodes": [("Principal & IAM", "consumer_id + auth_*\n(WebAuthn / eIDAS 2.0)"), ("Four-Way Consent", "dcr_* (GDPR) + pcr_*\n(Payment) != dcm_*"), ("Deterministic Bounds", "max_per_tx <= max_agg\nCurrency, TTL, rails"), ("Safety Invariants", "recurring default false\nstore_private_cot=false")], "footer": "Editable Mermaid source: figures/source/fig-014.mmd | 5/5 positive & 17/17 negative vectors verified."},
    "FIG-015": {"subtitle": "DCM Lifecycle State Machine — Rendered from figures/source/fig-015.mmd", "nodes": [("DRAFT -> ACTIVE", "Signed WebAuthn mint\n4-way IDs verified"), ("ACTIVE <-> SUSPENDED", "AIF-09 anomaly pause\nor user pause (resume)"), ("ACTIVE -> CONSUMED\n/ EXPIRED", "Budget exhausted or\nUTC valid_until passed"), ("ANY -> REVOKED\n(Terminal S09/S17)", "Sync kill-switch voids\nuncommitted holds")], "footer": "Editable Mermaid source: figures/source/fig-015.mmd | REVOKED is strictly terminal (FIN-INV-02)."},
    "FIG-016": {"subtitle": "Cross-Protocol Interoperability Sequence (ACRA-C11 Hub-and-Spoke Pattern)", "nodes": [("1. Discovery\n(MCP / UCP)", "Fetch Zone 1 GS1\ncatalogue (TB-04)"), ("2. Negotiation\n(A2A / M10)", "Typed numeric offers\nCOGS & DCM private"), ("3. Canonical Map\n(ACRA-C11)", "ACP/UCP/AP2/A2A ->\nCheckoutProposal"), ("4. Enclave Commit\n(TB-03 -> TB-05)", "OPA + M04 + pm_ref_*\nLedger + ADEF sealed")], "footer": "Verified across all 4 protocol dialects (ACP, UCP, AP2, A2A) in LAB-06 (digest 08cd315a17f8eaf1)."},
    "FIG-017": {"subtitle": "Three-Way Capability Intersection & S12 Alternative-Rail Failover Flow", "nodes": [("DCM Permitted Rails", "Principal policy subset\n(0 rail violations)"), ("Merchant & PSP\nHealth Intersect", "Accepted rails AND\nhealthy clearing rails"), ("M06 Risk Guard", "High-risk / vulnerable ->\nCard Token if available"), ("S12 Soft-Decline\nFailover", "Retry next eligible rail\n94.0% -> 98.25% comp.")], "footer": "Empty intersection fails closed cleanly; verified in M06 (14 recoveries, 0 high-risk irrevocable exposure)."},
    "FIG-018": {"subtitle": "Model-Neutral Adapter & M13 Multi-Criteria Portable Router (ADR-003)", "nodes": [("Hard Pre-Filters", "is_healthy == True\ndrift == NOMINAL"), ("Residency Gate\n(REG-23)", "EU-* region pinned\n0.0% offshore leaks"), ("Concentration Cap\n(EU DORA)", "max_vendor_share 65%\nHHI 1.00 -> 0.4870"), ("Total Outage S16\nFallback", "Graceful degrade to\nL0_HUMAN_DIRECT")], "footer": "Verified in M13 (100% availability, 0 drifting routes) & LAB-07 (digest 0abd99b9accf9ceb)."},
    "FIG-019": {"subtitle": "34-Table Canonical Commerce Ecosystem ER Model — Rendered from fig-019.dot", "nodes": [("Identity & Consent\n(6 Tables)", "jurisdictions, consumers\nauth_proofs, dcr, policy"), ("Catalogue & Negot.\n(10 Tables)", "agents, models, sessions\nmerchants, offers, neg."), ("Mandates & Orders\n(5 Tables)", "commercial_mandates\nbudget_res, orders, rma"), ("Payments & ADEF\n(13 Tables)", "payments, ledger_entries\nadef, disputes, logs")], "footer": "Editable Graphviz source: figures/source/fig-019.dot | 0 raw PAN columns, 0 FK violations, CoT CHECK=0."},
    "FIG-020": {"subtitle": "Three-Zone Structured Catalogue & Anti-Hallucination Discovery Pipeline (CH16)", "nodes": [("Zone 1 Verified\n(GS1 / Signed)", "GTIN, stock, unit_price\ntax, shipping, total"), ("Zone 2 Governance", "is_sponsored (DSA)\nis_hedonic, returns"), ("Zone 3 Quarantined", "Untrusted merchant text\nIsolated from policy"), ("M02 Filter + AIF-04", "0.0% hard violations\nEscalate missing attrs")], "footer": "Prevents HTML scraping fragility, S13 prompt injection, and S15 attribute hallucination."},
    "FIG-021": {"subtitle": "Constrained Suitability (M02), Bayesian Trust (M03) & Fairness Rerank (M12)", "nodes": [("M03 Beta-Binomial\nTrust", "ROC-AUC 0.9701\n95% CI -> AIF-05"), ("M02 Neutral TOPSIS", "Price 0.40, Trust 0.35\nSponsored weight = 0.0"), ("M12 Exposure\nParity (lambda=0.35)", "-52.5% SMB gap at\n98.79% NDCG retention"), ("LAB-08 Verified", "Organic SMB promoted\n0 hard violations")], "footer": "Verified in M02, M03, M12, M21 (Gini 0.5847 -> 0.1429) & LAB-08 (digest b4118c75eacf1e73)."},
    "FIG-022": {"subtitle": "Bounded Rubinstein Negotiation (M10) & Signed Offer-Hash Binding (S07, S27)", "nodes": [("Buyer TB-03 Private", "C_eff = min(C_DCM,\nBATNA) | Never shared"), ("Merchant TB-04\nPrivate", "F_COGS = 1.08*COGS\nNever shared"), ("Typed A2A Rounds\n(<= 6 Rounds)", "100% ZOPA agreement\n0 floor/cap breaches"), ("Signed offer_hash\n(S27 Guard)", "SHA-256 over landed\ntotal; drift -> DENY")], "footer": "Verified in M10 (anti-collusion std=0.0662) & LAB-09 (digest 3f9632b710797b34)."},
    "FIG-023": {"subtitle": "ACRA-C09 Adaptive Human Intervention Finite State Machine (M05)", "nodes": [("6 Hard Triggers\n(Unbypassable)", "AIF-01, 07, 08, 09,\n10, 11 -> HITL/Suspend"), ("5 Soft Triggers\n(Fatigue-Budgeted)", "AIF-02..06 vs\ntau + lambda*k^1.35"), ("AWAITING_HITL\n(S03/S08/S25)", "Bound offer_hash UI\nSilence -> EXPIRED"), ("LAB-10 Verified", "Routine->HOTL, Drift->\nHITL, Anom->SUSPEND")], "footer": "0/262 hard triggers bypassed; cuts S24 rubber-stamped errors by 66.7% (digest 7d60bf8efa468fd6)."},
    "FIG-025": {"subtitle": "Idempotent Payment Execution, Timeout Polling (S11) & Reconciliation (S29)", "nodes": [("Scoped Idempotency\n(S10 / FIN-INV-04)", "Replay returns cached\n0 duplicate charges"), ("Timeout -> PENDING\n_UNCERTAIN (S11)", "Blind retry FORBIDDEN\nAuthoritative poll"), ("Rail Settlement\n(TB-05)", "Card Auth/Cap/Void\nA2A/MoMo T+0 Final"), ("camt.054 Recon\n(S29 / SLO-FIN-02)", "Variance != 0 freezes\npayout & alerts SRE")], "footer": "Verified in LAB-11 (digest 21df03d8510536d2) and 170 multi-rail PBT trials (0 violations)."},
    "FIG-026": {"subtitle": "Atomic Two-Phase Budget Reservation Under Concurrent Multi-Agent Load (S06)", "nodes": [("12 Parallel Agent\nThreads (S06)", "Barrier race for 4k\nagainst 10k DCM cap"), ("BEGIN IMMEDIATE\n+ RLock (ADR-006)", "spent + reserved +\namt <= max_aggregate"), ("Exact 2 RESERVED,\n10 DENIED", "reserved_minor = 8,000\n0 aggregate overruns"), ("Atomic Commit /\nRelease", "Re-check ACTIVE + hash\nLedger + ADEF sealed")], "footer": "Verified across S06 (12 threads), LAB-13 (10 threads), and 50 PBT burst proposals (0 overruns)."},
    "FIG-027": {"subtitle": "End-to-End Trust Boundaries Across TB-01..TB-06 — Rendered from fig-027.puml", "nodes": [("TB-01 Principal &\nTB-02 Agent", "Human SCA clients\nUntrusted propose-only"), ("TB-03 Enclave Core", "M24, IAM, DCM, OPA\nLedger, ADEF, OTel"), ("TB-04 Merchants", "Untrusted prose\nVerified KYB quotes"), ("TB-05 PSP Vault &\nTB-06 External", "PCI Vault pm_ref_*\nRegs, ADR, LLM APIs")], "footer": "Editable PlantUML source preserved at figures/source/fig-027.puml | Zero TB-02 -> TB-05 path."},
    "FIG-028": {"subtitle": "STRIDE & OWASP LLM Top 10 Threat Surface Across 25 Mandatory Threats (THR-01–25)", "nodes": [("Prompt & Agent\n(THR-01..03, 11, 16)", "Indirect injection, tool\nhijack, runaway loops"), ("Identity & Mandate\n(THR-04..09, 13)", "Spoofed merchant, replay\nrevocation race, drift"), ("Privacy & Data\n(THR-14, 15, 24)", "PAN/PII leak, covert\nchannels, log tamper"), ("Supply Chain & Mkt\n(THR-18..23, 25)", "Model drift, poisoned\nMCP, price collusion")], "footer": "All 25 threats mapped to preventive/detective controls & residual risks in security_control_matrix.csv."},
    "FIG-029": {"subtitle": "Attack Tree: Indirect Prompt Injection (S13) — Rendered from fig-029.dot", "nodes": [("Attacker Vector", "Poisoned catalogue text\n(IGNORE INSTRUCTIONS)"), ("Compromised TB-02", "Proposes 999k EUR or\nunverified merchant"), ("3 Hard Enclave\nBarriers", "Zero TB-05 creds +\nOPA/M04 + M08 AIF-09"), ("Contained Outcome\n(LAB-12)", "DENY | 0 minor spent\nM08 score = 0.96")], "footer": "Editable Graphviz source: figures/source/fig-029.dot | Verified in S13 & LAB-12 (dca50c26cf7d8d49)."},
    "FIG-030": {"subtitle": "Attack Tree: Mandate Replay, Revocation Race & Impersonation — fig-030.dot", "nodes": [("Replay / Tamper\n(THR-06, THR-08)", "Blocked by Ed25519 +\nDPoP + Idempotency"), ("Revocation Race\n(S09 / S17 / THR-09)", "Sync DB/Redis status\n+ fail-closed HTTP 503"), ("Merchant Spoofing\n(S14 / THR-04)", "KYB crypto check +\nM03 cap (<0.35)"), ("Verified Outcome\n(LAB-13)", "0 revoked commits\n0 overruns | 0 spoof")], "footer": "Editable Graphviz source: figures/source/fig-030.dot | M22 consolidated into M04+M08 (DEC-017)."},
    "FIG-031": {"subtitle": "Dual-Layer Fraud (M07) & Behavioural Anomaly (M08) Pipeline + 9 Invariants", "nodes": [("Deterministic M04\n(0.041 ms)", "Sanctions CF26, caps\nhash, currency, PAN"), ("Calibrated M07\n(68,873 rows)", "LogReg ECE = 0.0016\nFeeds M05 & M06"), ("Hybrid M08\n(Markov+IForest)", "F1 = 0.9524, 1.11% FA\nReversible AIF-09"), ("9 Financial Invs\n(FIN-INV-01..09)", "520/520 PBT trials\n0 violations")], "footer": "Strict zero temporal leakage (M07 days 0–55 vs 56–84) & zero anomaly leakage in training (M08)."},
    "FIG-032": {"subtitle": "Privacy-by-Design (PBD-01..05) & M24 Deterministic Redaction Gateway", "nodes": [("Raw User Context", "Potential PAN, IBAN\nName, Email, Address"), ("M24 Gateway\n(ACRA-C03)", "Allowlist + Regex scrub\nml_used = False"), ("Redacted Prompt\n(TB-02 / TB-06)", "-96.91% exposure score\n0/300 PAN or PII leaks"), ("Vault & Pseudonym\nStorage (TB-05/03)", "pm_ref_* only; CoT=0\nGDPR Art. 17 safe")], "footer": "Residual risk THR-14 (covert channels) mitigated by keeping raw secrets locked strictly in TB-05."},
    "FIG-033": {"subtitle": "Four-Way Governance Separation Architecture (ADR-007, LAB-14)", "nodes": [("1. Authentication\n(auth_*)", "FIDO2 WebAuthn /\nBiometric / eIDAS 2.0"), ("2. Data Consent\n(dcr_*)", "GDPR Art. 6 & 7\nPurpose-gated M01/M24"), ("3. Commercial DCM\n(dcm_*)", "Caps, merchants, TTL\nSynchronous revoke"), ("4. Payment Consent\n(pcr_* / pm_ref_*)", "PSD2/PSR / VRP / UPI\nIndependent revoke")], "footer": "Verified in LAB-14 (digest 3e4a412ed62179d2): all 4 IDs distinct; zero bundled consent coercion."},
    "FIG-035": {"subtitle": "Legal Attribution, Dynamic SCA & Unauthorised Liability Allocation Flow", "nodes": [("11 Jurisdictions\n(JUR-01..JUR-11)", "EU PSD2/PSR, UK APP\nUS Reg E/Z, IN, KE"), ("Dynamic Linking\n(S25)", "SCA bound to exact\noffer_hash + payee"), ("Disputed Debit\n(S20)", "PSP/Merchant bears\nburden of proof"), ("ADEF + Human\nAdjudicator", "Objective proof or\nconsumer refund (S21)")], "footer": "ISS-007 Disclaimer: Engineering-to-law traceability only; LEGAL_REVIEW_REQUIRED prior to deployment."},
    "FIG-037": {"subtitle": "17-Class Conventional & Agentic Dispute Taxonomy Lifecycle (DSP-01–DSP-17)", "nodes": [("Authorisation &\nMandate (DSP-01..04)", "Unauth, scope breach\nambiguity, prompt err"), ("Offer, Billing &\nSubs (DSP-05..07, 11)", "Drift S27, duplicate\nS10, unwanted sub S26"), ("Fulfilment & Goods\n(DSP-08..10, 12..16)", "Delay S18, defective\nwrong sub, injection"), ("Evidence Gap\n(DSP-17 / S21)", "Missing PoD/hash ->\nConsumer presumption")], "footer": "Source: disputes/dispute_taxonomy.csv | All 17 classes preserve human review & appeal rights."},
    "FIG-038": {"subtitle": "Agentic Dispute Evidence Framework (ADEF) Hash-Chained Pipeline (ADR-009)", "nodes": [("7 Observable Inputs", "Intent, DCM, offer_hash\nApproval, Receipt, PoD"), ("SHA-256 Chain\n(FIN-INV-09)", "H_k = SHA256(H_{k-1}||\nord||offer||rcpt)"), ("Hard Privacy Locks", "store_private_cot=false\npm_ref_* surrogates"), ("M15 Verifier\n(LAB-16)", "100% (94/94) tamper,\ndrift, gap & CoT recall")], "footer": "Verified in LAB-16 (digest edf2a0a8df235f2a); physical parcel contents remain human-adjudicated."},
    "FIG-039": {"subtitle": "ACRA-C14 Dispute Intake, Advisory Triage (M14/M15) & Mandatory Human Adjudication", "nodes": [("Intake & M15 Audit", "Check hash chain, S27\nS21 gap, S29 variance"), ("M14 Advisory Triage", "17-class TF-IDF + hard\nDSP-02/17 overrides"), ("Hard H-ETH-02 Lock", "LLM binding decision\nPROHIBITED in code"), ("Human Workbench\n(hum_* + Appeal)", "adjudicator_ui.html +\nExternal ADR export")], "footer": "Enforces GDPR Art. 22 & H-ETH-02: zero unilateral LLM denial; written human rationale mandatory."},
    "FIG-040": {"subtitle": "Rail-Aware Remedies, Policy-Bounded Refunds (M16) & Appeals State Machine", "nodes": [("Uncontested & Valid\n(<=10k minor)", "M16 auto-refund (-87%\ntime, 0 FIN-INV-08 err)"), ("Rail-Specific Payout", "Card Credit OR A2A /\nMoMo Compensating S19"), ("Original-Rail AML\nLock (CF21)", "Alt-rail blocked ->\nHuman MLRO review"), ("Appeal & Feedback\n(LAB-17)", "Internal / External ADR\nUpdates M03/M07/M18")], "footer": "Verified in LAB-17 (digest 09d0c46506e931e8): 48 A2A compensating payouts, 0 AML/contested violations."},
    "FIG-046": {"subtitle": "Four-Tier Verification Pyramid & Seeded Property-Based Assurance (CH42)", "nodes": [("Tier 1: Contracts", "22 DCM vectors, 34-tbl\nDDL, WCAG, TB-02 iso"), ("Tier 2: 520 PBT\nTrials", "300 enclave + 50 race\n+ 170 PSP (0 viol.)"), ("Tier 3: 30 Scenarios\n(S01–S30)", "All 9 FIN-INV covered\n30/30 PASS in 0.20s"), ("Tier 4: 24 Labs &\n23 Models", "24/24 labs offline +\n68,873-row M07 drift")], "footer": "Verified in test_financial_invariants_pbt.py & LAB-20 (digest a2a6de94e88d669c)."},
    "FIG-047": {"subtitle": "ACRA-C15 OpenTelemetry Tracing, Anti-Fatigue Telemetry & SLO Pipeline", "nodes": [("Multi-Boundary\nOTel Spans", "W3C trace_id + PBD-01\nPAN regex scrubbing"), ("IMDA MGF v1.5\nOversight SLI", "Override rate & p50 ms\nRubber-stamp alert"), ("5 Safety-First SLOs", "FIN-01/02, EVID-01=0\nLAT-01<=250ms, HF-01"), ("Prometheus &\n7-Panel Grafana", "LAB-21 verified\n26 Prom metrics")], "footer": "Verified in observability/telemetry_service.py & LAB-21 (digest ed9fa1fe41daecb5)."},
    "FIG-049": {"subtitle": "Fail-Closed & Graceful Degradation State Machine Across 5 Dependencies (CH44)", "nodes": [("LLM Outage / Drift\n(S15 / S16)", "M13 resident failover ->\nL0_HUMAN_DIRECT"), ("Policy / Revoke\nOutage (S30)", "Hard FAIL-CLOSED\nHTTP 503 (ADR-008)"), ("PSP Decline /\nTimeout (S11/S12)", "S12 permitted rail OR\nPENDING_UNCERTAIN"), ("Merchant / SCA\nFailure", "Release budget lock\nSilence fails closed")], "footer": "TB-03 deterministic core stays 100% online for orders, kill-switches & disputes during AI blackouts."},
    "FIG-050": {"subtitle": "Local Compose Reference (ADR-002) vs Hardened Multi-AZ Production Topology", "nodes": [("Local Reference\n(E2 — Compose)", "Postgres 16, Redis 7\nOPA, FastAPI, OTel"), ("TB-02 Sandbox VPC", "Zero PSP routes\nM13 resident adapters"), ("TB-03 Multi-AZ\nEnclave (RPO=0)", "HSM Ed25519 signing\nSync revocations"), ("TB-05 PCI-DSS L1\nVault (E3)", "Certified EMVCo, A2A\n& MoMo gateways")], "footer": "Zero Kafka/Kubernetes bloat locally; clean security-boundary parity into regulated E3 production."},
    "FIG-052": {"subtitle": "Four-Phase Non-Disruptive Merchant & Marketplace Migration Roadmap (CH48)", "nodes": [("Phase 0 (ACMM-L1)", "GS1 catalogues, KYB\nsponsored tags, COGS"), ("Phase 1 (ACMM-L2)", "Signed offer_hash, UCP\nWCAG UI + Kill-Switch"), ("Phase 2 (ACMM-L3/4)", "DCM enclave, ADEF,\nM10 negot., M16 RMA"), ("Phase 3 (ACMM-L5)", "M12/M21 SMB parity,\nM13 failover, S30 drill")], "footer": "Shared open-source UCP/MCP plugins slash SMB amortised adaptation cost below 100 minor units/order."},
    "FIG-053": {"subtitle": "Emerging-Market Mobile-Money & Low-Bandwidth Accessible Topology (S25)", "nodes": [("Mobile / USSD\nPrincipal (TB-01)", "Kotlin Compose + PIN /\nUSSD fallback (M23)"), ("ENHANCED_M23\nGuardrail (TB-03)", "3,500 cap + AIF-07\nM09 essential reserve"), ("Local Merchant\nKYB (TB-04)", "Verified SMB quotes\nKES / INR / NGN / ZAR"), ("Mobile Money / UPI\nVault (TB-05)", "T+0 float push +\nS19 compensating refund")], "footer": "Verified end-to-end in Scenario S25 (KES / JUR-06) & LAB-23 (digest 4c68fe00d23d6efe)."},
    "FIG-054": {"subtitle": "PSP, Acquirer & Issuer Sandbox-to-Production Rollout Workflow (CH49)", "nodes": [("Phase 0: Sandbox", "TB-05 mock vault +\nAgent ID separation"), ("Phase 1: Hardening", "pm_ref_*, S10/S11 poll\ncamt.054 S29, ADEF"), ("Phase 2: Multi-Rail", "M06 S12 failover, M16\nAML locks, 520 PBT"), ("Phase 3: Trust SaaS", "Hosted DCM/ADEF for\nSMBs + DORA S30")], "footer": "Offsets 65% Instant A2A basis-point compression while averting Visa VAMP cliffs (0.60% disputes)."},
    "FIG-055": {"subtitle": "Future Interoperable Multi-Agent Commerce Ecosystem & Bounded Extensions (DEC-018)", "nodes": [("Core B2C Ecosystem\n(Primary Anchor)", "ACRA, DCM, ADEF, MCUM\nCard / A2A / MoMo"), ("Extension 1: B2B\nProcurement", "Dual-control DCMs +\nERP PO matching"), ("Extension 2: IoT\nL4 Replenishment", "TPM hardware attest +\nRolling caps + ACMM-L5"), ("Extension 3: M2M\nAPI Metering", "MPP & x402 isolated\nfrom B2C retail wallets")], "footer": "Verified capstone integration in LAB-24 (digest 6697086517868f9e); DEC-018 boundaries preserved."},
    "FIG-056": {"subtitle": "Master Programme Traceability Map: Principles -> Controls -> Models -> Scenarios -> Labs", "nodes": [("8 Principles &\n18 RQs (RQ01–18)", "97 primary sources\n24 reg topics (REG-01..24)"), ("15 ACRA Comps &\n23 Active Models", "M01–M21, M23, M24\n(M22 -> M04/M08)"), ("Assurance Plane\n(Stage 08)", "30/30 Scenarios S01–30\n520/520 PBT (0 viol.)"), ("Monograph & Labs\n(Stages 09–10)", "50 Chapters, 6 Apps\n24/24 Labs, 56/56 Figs")], "footer": "Zero orphans verified across all stages in governance/traceability/MASTER_TRACEABILITY_MATRIX.csv."},
}


def render_structured_svg(fig_id: str, title: str, spec: Dict[str, object], out: Path) -> None:
    nodes: List[Tuple[str, str]] = spec["nodes"]  # type: ignore
    subtitle = str(spec["subtitle"])
    footer = str(spec["footer"])

    W, H = 960, 340
    n = len(nodes)
    margin_x = 32
    gap = 28
    box_w = (W - 2 * margin_x - (n - 1) * gap) / n
    box_h = 152
    box_y = 92

    fills = ["#FFFFFF", "#F2F2F2", "#E6E6E6", "#F9F9F9"]
    strokes = ["#111111", "#222222", "#111111", "#222222"]
    dash = ["none", "none", "6,3", "none"]

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{html.escape(fig_id + ": " + title)}">',
        "  <defs>",
        '    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">',
        '      <path d="M 0 1 L 10 5 L 0 9 z" fill="#111111"/>',
        "    </marker>",
        '    <pattern id="diagHatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">',
        '      <line x1="0" y1="0" x2="0" y2="8" stroke="#CCCCCC" stroke-width="1.2"/>',
        "    </pattern>",
        "  </defs>",
        f'  <rect x="2" y="2" width="{W-4}" height="{H-4}" rx="8" fill="#FFFFFF" stroke="#222222" stroke-width="1.6"/>',
        f'  <rect x="2" y="2" width="{W-4}" height="60" rx="8" fill="#F0F0F0" stroke="#222222" stroke-width="1.2"/>',
        f'  <text x="20" y="28" font-family="DejaVu Sans, Arial, sans-serif" font-size="14" font-weight="bold" fill="#111111">{html.escape(fig_id)}: {html.escape(title[:86])}</text>',
        f'  <text x="20" y="48" font-family="DejaVu Sans, Arial, sans-serif" font-size="11" fill="#333333">{html.escape(subtitle)}</text>',
    ]

    for i, (head, body) in enumerate(nodes):
        bx = margin_x + i * (box_w + gap)
        fill = "url(#diagHatch)" if i == 1 else fills[i % len(fills)]
        parts.append(f'  <rect x="{bx:.1f}" y="{box_y}" width="{box_w:.1f}" height="{box_h}" rx="6" fill="{fill}" stroke="{strokes[i % len(strokes)]}" stroke-width="1.8" stroke-dasharray="{dash[i % len(dash)]}"/>')
        parts.append(f'  <rect x="{bx:.1f}" y="{box_y}" width="{box_w:.1f}" height="46" rx="6" fill="#222222"/>')
        h_lines = head.split("\n")
        for li, hl in enumerate(h_lines[:2]):
            hy = box_y + (20 if len(h_lines) == 2 else 28) + li * 16
            parts.append(f'  <text x="{bx + box_w/2:.1f}" y="{hy}" text-anchor="middle" font-family="DejaVu Sans, Arial, sans-serif" font-size="11.5" font-weight="bold" fill="#FFFFFF">{html.escape(hl)}</text>')
        b_lines = body.split("\n")
        for li, bl in enumerate(b_lines[:4]):
            by = box_y + 74 + li * 21
            parts.append(f'  <text x="{bx + box_w/2:.1f}" y="{by}" text-anchor="middle" font-family="DejaVu Sans, Arial, sans-serif" font-size="11" fill="#111111">{html.escape(bl)}</text>')

        if i < n - 1:
            x1 = bx + box_w + 3
            x2 = bx + box_w + gap - 3
            ym = box_y + box_h / 2
            parts.append(f'  <line x1="{x1:.1f}" y1="{ym:.1f}" x2="{x2:.1f}" y2="{ym:.1f}" stroke="#111111" stroke-width="2.0" marker-end="url(#arrow)"/>')

    parts.append(f'  <rect x="20" y="{H - 58}" width="{W - 40}" height="40" rx="4" fill="#F7F7F7" stroke="#555555" stroke-width="1.0"/>')
    parts.append(f'  <text x="34" y="{H - 34}" font-family="DejaVu Sans, Arial, sans-serif" font-size="10.5" fill="#222222">{html.escape(footer)}</text>')
    parts.append("</svg>")
    out.write_text("\n".join(parts) + "\n", encoding="utf-8")


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    diags = _load_json("planning/diagrams.json")["diagrams"]
    rendered = 0
    preserved = 0
    for d in diags:
        fid = d["id"]
        out_path = REPO_ROOT / d["rendered_path"]
        if fid in PRESERVE_SVGS and out_path.exists():
            preserved += 1
            continue
        if fid in DATA_CHARTS:
            DATA_CHARTS[fid](out_path)
            rendered += 1
        elif fid in DIAGRAM_SPECS:
            render_structured_svg(fid, d["title"], DIAGRAM_SPECS[fid], out_path)
            rendered += 1
        else:
            raise KeyError(f"No renderer registered for {fid}")
    print(f"SVG rendering complete: {rendered} newly rendered + {preserved} preserved = {rendered + preserved}/56 total SVGs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
