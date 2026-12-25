"""The scoring rules, in one place.

The Excel formulas and the HTML tool follow exactly these rules; the tests check
that all three agree.

- A control applies when the facility level is chosen and level <= its max level.
- Score: Implemented 1, Partially 0.5, Not implemented 0. Not applicable is left
  out. A control not assessed yet counts as 0 in the compliance figure, so the
  figure never looks better than the evidence.
- Compliance % = total score / (applicable controls - Not applicable).
- A gap is an applicable control rated Partially or Not implemented.
"""

from __future__ import annotations

from dataclasses import dataclass

from kit_data import GAP_STATUSES, STATUSES, Row


@dataclass
class Summary:
    applicable: int = 0
    implemented: int = 0
    partial: int = 0
    not_implemented: int = 0
    na: int = 0
    score: float = 0.0

    @property
    def assessed(self) -> int:
        return self.implemented + self.partial + self.not_implemented + self.na

    @property
    def not_assessed(self) -> int:
        return self.applicable - self.assessed

    @property
    def gaps(self) -> int:
        return self.partial + self.not_implemented

    @property
    def compliance(self) -> float | None:
        denom = self.applicable - self.na
        return self.score / denom if denom > 0 else None

    @property
    def progress(self) -> float | None:
        return self.assessed / self.applicable if self.applicable else None


def row_score(row: Row, level: int | None, status: str | None) -> float | None:
    if not row.applies(level) or status is None:
        return None
    return STATUSES[status]["score"]


def is_gap(row: Row, level: int | None, status: str | None) -> bool:
    return row.applies(level) and status in GAP_STATUSES


def summarize(rows: list[Row], level: int | None, answers: dict[str, str], key=None) -> dict:
    """Summaries keyed by key(row) (None = overall)."""
    out: dict = {}
    for r in rows:
        k = key(r) if key else None
        s = out.setdefault(k, Summary())
        if not r.applies(level):
            continue
        s.applicable += 1
        st = answers.get(r.id)
        if st:
            setattr(s, st, getattr(s, st) + 1)
            sc = STATUSES[st]["score"]
            if sc is not None:
                s.score += sc
    return out
