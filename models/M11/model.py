"""M11: Consumer Trust Calibration — Static Confidence Baseline vs Dynamic Calibration Model.

Models dynamic consumer reliance calibration (Lee & See 2004; Dietvorst et al. 2015;
Balaskas 2026) comparing:
  - Static Overconfident Display (no uncertainty cue, no post-error transparency) -> misuse
    on errors followed by steep algorithm aversion (disuse) after a salient error.
  - Calibrated Uncertainty + Observable Rationale Display -> aligns simulated user reliance
    with true agent reliability (minimising ECE, misuse, and post-error disuse).

NOTE (DEC-005): Computational behavioural model over synthetic consumer personas; NOT human trials.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List


class TrustCalibrationSimulator:
    """State-space trust & reliance dynamics with asymmetric negative-error updating."""

    def __init__(
        self,
        initial_trust: float = 0.72,
        alpha_pos: float = 0.06,
        alpha_neg_unexplained: float = 0.32,
        alpha_neg_calibrated_with_undo: float = 0.14,
    ):
        self.initial_trust = initial_trust
        self.alpha_pos = alpha_pos
        self.alpha_neg_unexplained = alpha_neg_unexplained
        self.alpha_neg_calibrated_with_undo = alpha_neg_calibrated_with_undo

    def simulate_trajectory(
        self,
        trials: List[Dict[str, Any]],
        calibrated_display: bool = True,
    ) -> Dict[str, Any]:
        trust = self.initial_trust
        relied_probs: List[float] = []
        true_accs: List[float] = []
        misuse_count = 0
        disuse_count = 0
        appropriate_count = 0
        post_error_relied = []
        saw_error = False

        for t in trials:
            true_p = float(t["true_agent_accuracy"])
            is_correct = bool(t["agent_is_correct"])
            # Static display hides uncertainty (always shows confident ~0.92); calibrated shows true_p + cue
            displayed_conf = true_p if calibrated_display else 0.92
            # Reliance probability combines dynamic trust state and displayed confidence cue
            p_rely = max(0.02, min(0.98, 0.55 * trust + 0.45 * displayed_conf if calibrated_display else 0.75 * trust + 0.25 * displayed_conf))
            user_relies = p_rely >= 0.55

            relied_probs.append(p_rely)
            true_accs.append(1.0 if is_correct else 0.0)
            if saw_error:
                post_error_relied.append(1.0 if user_relies else 0.0)

            if user_relies and is_correct:
                appropriate_count += 1
            elif (not user_relies) and (not is_correct):
                appropriate_count += 1
            elif user_relies and (not is_correct):
                misuse_count += 1
            else:
                disuse_count += 1

            # Asymmetric trust state update (algorithm aversion after salient errors)
            if is_correct:
                trust = min(0.98, trust + self.alpha_pos * (1.0 - trust))
            else:
                saw_error = True
                decay = self.alpha_neg_calibrated_with_undo if calibrated_display else self.alpha_neg_unexplained
                trust = max(0.05, trust * (1.0 - decay))

        n = max(1, len(trials))
        brier = sum((p - y) ** 2 for p, y in zip(relied_probs, true_accs)) / n
        cal_gap = abs(sum(relied_probs) / n - sum(true_accs) / n)
        return {
            "appropriate_reliance_rate": round(appropriate_count / n, 4),
            "misuse_rate_error_following": round(misuse_count / n, 4),
            "disuse_rate_under_reliance": round(disuse_count / n, 4),
            "reliance_brier_score": round(brier, 4),
            "mean_calibration_gap": round(cal_gap, 4),
            "post_error_reliance_rate": round(sum(post_error_relied) / max(1, len(post_error_relied)), 4),
            "final_trust_state": round(trust, 4),
        }
