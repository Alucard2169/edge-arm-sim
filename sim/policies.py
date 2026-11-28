"""Policy specifications for the shift simulator (P0-4, W2, W5, W10, W22).

A policy is data, not code: a 4-cell table plus how each bit is
computed. Table codes list the path for the cells

    (High, Bad) (High, Good) (Low, Bad) (Low, Good)

with L = light-local, H = heavy-local, O = offload, so the thesis rule
is "HHLO" and always-heavy is "HHHH". The code, the thresholds and the
signal types together form `policy_id`, which is logged with every run
and attempt so the adherence check never needs a copy of the table
(W22).

Battery signals:
    soc     Low when state of charge < theta (the thesis design)
    pacing  Low when remaining energy < recent average power x
            remaining shift time ("will not last the shift at this pace")
    none    always High (battery-blind)

Network signals:
    reading Good when the measured link rate >= threshold (thesis design)
    map     Good when the rate predicted from a radio map of the aisle
            (path loss + spatial shadowing, no live measurement) >= threshold
    none    always Bad

Cascade (P1-3, W11, modelled): `kind="cascade"` runs light-local first.
Its confidence score is (d'/2 if the light grasp would succeed else
-d'/2) + N(0,1), with d' = sqrt(2) * Phi^-1(auc), so `auc` is the
probability that a successful grasp scores above a failed one. If the
score is below `tau`, the attempt escalates to offload when the network
bit is Good, else heavy-local, and the escalated model's grasp is used.
The AUC of GG-CNN's quality output on this task is not known; P1-2 is
meant to measure it. Results with this policy are conditional on auc.

Oracle: `kind="oracle"` ignores the table and, per attempt, picks the
path maximising p - mu*e/e_ref - nu*t/t_ref using the realised upload
rate and GPU state (docs/objective.md, O2, Lagrangian form). It is a
reference, not a proven bound.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass

PATH_CODES = "LHO"
PATH_NAMES = ("light-local", "heavy-local", "offload")
CELL_NAMES = ("High,Bad", "High,Good", "Low,Bad", "Low,Good")
RULE_CODE = "HHLO"


@dataclass(frozen=True)
class Policy:
    code: str = RULE_CODE          # 4 letters over L/H/O
    battery: str = "soc"           # soc | pacing | none
    theta: float = 0.30
    network: str = "reading"       # reading | map | none
    rate_thr_mbps: float = 2.0
    hysteresis: float = 0.0        # dB band around the received power the threshold needs
    kind: str = "table"            # table | oracle | cascade
    mu: float = 0.0                # oracle energy weight
    nu: float = 0.0                # oracle time weight
    tau: float = 0.0               # cascade escalation threshold
    auc: float = 0.8               # cascade: assumed AUC of the light model's confidence

    @property
    def table(self) -> tuple[int, int, int, int]:
        return tuple(PATH_CODES.index(c) for c in self.code)

    @property
    def battery_blind(self) -> bool:
        return self.battery == "none" or self.code[:2] == self.code[2:]

    @property
    def network_blind(self) -> bool:
        return self.network == "none" or (self.code[0] == self.code[1] and self.code[2] == self.code[3])

    @property
    def policy_id(self) -> str:
        if self.kind == "oracle":
            return f"oracle(mu={self.mu:g},nu={self.nu:g})"
        if self.kind == "cascade":
            return f"cascade(auc={self.auc:g},tau={self.tau:g},net={self.network}@{self.rate_thr_mbps:g}Mbps)"
        parts = [self.code]
        if self.code[:2] != self.code[2:]:
            parts.append(f"bat={self.battery}" + (f"@{self.theta:g}" if self.battery == "soc" else ""))
        if not (self.code[0] == self.code[1] and self.code[2] == self.code[3]):
            parts.append(f"net={self.network}@{self.rate_thr_mbps:g}Mbps")
            if self.hysteresis:
                parts.append(f"hyst={self.hysteresis:g}dB")
        return " ".join(parts)


def all_codes() -> list[str]:
    return ["".join(c) for c in itertools.product(PATH_CODES, repeat=4)]


def canonical(policies: list[Policy]) -> list[Policy]:
    """Drop policies identical in behaviour (same policy_id)."""
    seen, out = set(), []
    for p in policies:
        if p.policy_id not in seen:
            seen.add(p.policy_id)
            out.append(p)
    return out


def constant(path_code: str) -> Policy:
    return Policy(code=path_code * 4)


REFERENCE = {
    "rule (HHLO)": Policy(),
    "always-light": constant("L"),
    "always-heavy": constant("H"),
    "always-offload": constant("O"),
}
