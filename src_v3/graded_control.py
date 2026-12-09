"""Feasibility-graded recovery control (FGRC).

Motivation (from the v2 study): a fixed empirical error margin plus persistent-
arrival stress paths emptied the feasible set at most decisions, so a fallback
rule, not the optimizer, ran the building. FGRC keeps the same rollout,
candidate library, thermal ensemble and recovery policy, but screens candidates
with a ladder of progressively less conservative exposure tests and always
optimizes the same soft objective inside the first non-empty tier:

  tier 0: full error envelope + persistent-arrival stress paths
  tier 1: half envelope       + persistent-arrival stress paths
  tier 2: nominal prediction  (no envelope, no stress paths)
  tier 3: no screen (soft recovery objective over model-valid candidates)

Objective in every tier: J = J_E + lambda * J_X  (lambda = 1 cost unit per K h),
identical to the soft recovery controller. Only the admissible set changes.
"""
import numpy as np
import pandas as pd
from control import DT_H, H, discomfort, native, tariff, thermal_features, weather_path
from recovery_control import RecoveryMPC, candidate_actions, envelope_discomfort, recovery_setpoint

import os
# Ladder can be varied for ablations through environment variables, e.g.
# FGRC_KAPPA="1,0" FGRC_STRESS="1,0". Defaults are the published design.
KAPPA = tuple(float(x) for x in os.environ.get('FGRC_KAPPA', '1,0.5,0').split(','))
STRESS = tuple(bool(int(x)) for x in os.environ.get('FGRC_STRESS', '1,1,0').split(','))
LAMBDA = float(os.environ.get('FGRC_LAMBDA', '1'))
# 'ladder' (FGRC) or 'penalty' (exact-penalty soft-constraint MPC: J + RHO*max(0, rho_1 - B) over valid candidates)
MODE = os.environ.get('FGRC_MODE', 'ladder')
RHO = float(os.environ.get('FGRC_RHO', '100'))
assert len(KAPPA) == len(STRESS)


class GradedRecoveryMPC(RecoveryMPC):
    def choose(self, ts, temp, last_temp, observed, outdoor, solar):
        if native(ts) > 25:
            return np.full(5, native(ts)), {'feasible': True, 'candidates': 0, 'predicted_risk': 0, 'tier': -1}
        probabilistic = self.scenarios(ts, np.where(np.isfinite(observed), observed, 1))
        occ = np.concatenate([probabilistic, np.ones((len(self.coef), H, 5))])
        n_prob = len(probabilistic)
        models = np.r_[np.arange(n_prob) % len(self.coef), np.arange(len(self.coef))]
        actions, duration = candidate_actions()
        c, s = len(actions), len(occ)
        t = np.broadcast_to(temp, (c, s, 5)).copy()
        last = np.broadcast_to(last_temp, (c, s, 5)).copy()
        mass = np.broadcast_to(self.mass if self.mass is not None else temp, (c, s, 5)).copy()
        visit = np.broadcast_to(self.state.visit, (c, s, 5)).copy()
        bound = [visit.copy() for _ in KAPPA]
        peak = [b.copy() for b in bound]
        empty = np.broadcast_to(self.state.empty, (c, s, 5)).copy()
        cost = np.zeros((c, s)); soft = cost.copy()
        invalid = np.zeros(c, dtype=bool)
        weather = weather_path(self.weather_history, ts, outdoor, solar, H)
        first = None
        for k in range(H):
            clock = ts + pd.Timedelta(minutes=5*k)
            base = native(clock)
            prefix = np.broadcast_to(np.clip(base + actions[:, k, :], 23.3, 29.4)[:, None, :], (c, s, 5))
            backup = recovery_setpoint(clock, t, visit, self.budget)
            sp = np.where((k < duration)[:, None, None], prefix, backup)
            if base > 25:
                sp[:] = base
            if first is None:
                first = sp[:, 0].copy()
            o = np.broadcast_to(occ[:, k], (c, s, 5))
            f = (thermal_features(t, last, sp, o, *weather[k], clock, mass) - self.mean) / self.scale
            pred = np.einsum('csf,sof->cso', f, self.coef[models]) + self.intercept[models][None]
            invalid |= (np.abs(pred[:, :, :5]) > 2).any(axis=(1, 2)) | ~np.isfinite(pred).all(axis=(1, 2))
            nxt = t + np.clip(pred[:, :, :5], -2, 2)
            mid = (t + nxt) / 2
            inc = o * discomfort(mid) * DT_H
            empty = np.where(o < .5, empty + 1, 0)
            reset = empty >= 2
            visit = np.where(reset, 0, visit) + inc
            for j, kappa in enumerate(KAPPA):
                b_inc = inc if kappa == 0 else o * envelope_discomfort(mid, kappa*self.lower[k], kappa*self.upper[k]) * DT_H
                bound[j] = np.where(reset, 0, bound[j]) + b_inc
                peak[j] = np.maximum(peak[j], bound[j])
            energy = np.maximum(pred[:, :, 5], 0)
            cost += tariff(clock) * energy
            if clock.dayofweek < 5 and 14 <= clock.hour < 18:
                cost += self.price_weight * .15 * energy
            soft += inc.sum(axis=2)
            last, t = t, nxt
            mass += (t - mass) / 72
        objective = cost[:, :n_prob].mean(axis=1) + LAMBDA * soft[:, :n_prob].mean(axis=1)
        scores = []
        for j in range(len(KAPPA)):
            risk = peak[j].max(axis=2)
            tail = np.sort(risk[:, :n_prob], axis=1)[:, -4:].mean(axis=1)
            scores.append(np.maximum(tail, risk[:, n_prob:].max(axis=1)) if STRESS[j] else tail)
        valid = ~invalid
        if not valid.any():
            command = recovery_setpoint(ts, temp, self.state.visit, self.budget)
            return command, {'feasible': False, 'tier': 4, 'candidates': c, 'all_models_invalid': True,
                             'predicted_risk': None, 'forecast_rooms_found': self.forecast_room_coverage}
        if MODE == 'penalty':
            pen = objective + RHO * np.maximum(scores[0] - self.budget, 0)
            eligible = np.flatnonzero(valid); best = eligible[np.argmin(pen[eligible])]
            return first[best], {'feasible': bool(scores[0][best] <= self.budget + 1e-9), 'tier': -2, 'candidates': c,
                'admissible': int((valid & (scores[0] <= self.budget + 1e-9)).sum()), 'candidate_index': int(best),
                'predicted_risk': float(scores[0][best]), 'predicted_nominal_risk': float(scores[-1][best]),
                'predicted_objective': float(objective[best]), 'invalid_model_candidates': int(invalid.sum()),
                'forecast_rooms_found': int(self.forecast_room_coverage)}
        tier, admissible = len(KAPPA), valid
        for j, score in enumerate(scores):
            ok = valid & (score <= self.budget + 1e-9)
            if ok.any():
                tier, admissible = j, ok
                break
        eligible = np.flatnonzero(admissible)
        best = eligible[np.argmin(objective[eligible])]
        return first[best], {'feasible': True, 'tier': int(tier), 'candidates': c,
            'admissible': int(admissible.sum()), 'candidate_index': int(best),
            'predicted_risk': float(scores[0][best]), 'predicted_nominal_risk': float(scores[-1][best]),
            'predicted_objective': float(objective[best]), 'invalid_model_candidates': int(invalid.sum()),
            'forecast_rooms_found': int(self.forecast_room_coverage)}
