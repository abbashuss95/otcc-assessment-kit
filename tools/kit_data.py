"""Load the OTCC catalog and the kit's own text into one list of rows.

Used by build_kit.py and the tests. Users of the kit never need to run this.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
UPSTREAM = DATA / "upstream"

# Status labels exactly as they appear in the Excel drop-down.
# The HTML tool uses the keys and matches imported workbooks by these labels.
STATUSES = {
    "implemented": {"label": "Implemented - مطبق", "en": "Implemented", "ar": "مطبق", "score": 1.0},
    "partial": {"label": "Partially implemented - مطبق جزئياً", "en": "Partially implemented",
                "ar": "مطبق جزئياً", "score": 0.5},
    "not_implemented": {"label": "Not implemented - غير مطبق", "en": "Not implemented",
                        "ar": "غير مطبق", "score": 0.0},
    "na": {"label": "Not applicable - لا ينطبق", "en": "Not applicable", "ar": "لا ينطبق", "score": None},
}
STATUS_ORDER = ["implemented", "partial", "not_implemented", "na"]
GAP_STATUSES = ("partial", "not_implemented")

MAPPING_COLUMNS = [
    # (key, source file, framework id, header)
    ("iec62443_3_3", "official", "iec62443-3-3", "IEC 62443-3-3 (NCA annex)"),
    ("iec62443_2_1", "official", "iec62443-2-1", "IEC 62443-2-1 (NCA annex)"),
    ("nist_csf_2", "inferred", "nist-csf-2.0", "NIST CSF 2.0 (inferred)"),
    ("nist_800_53r5", "inferred", "nist-sp800-53r5", "NIST SP 800-53r5 (inferred)"),
]


@dataclass
class Row:
    id: str
    kind: str  # "main" or "sub"
    domain_id: str
    domain_en: str
    domain_ar: str
    subdomain_id: str
    subdomain_en: str
    subdomain_ar: str
    title_en: str
    title_ar: str
    max_level: int
    has_subcontrols: bool
    evidence_en: str
    evidence_ar: str
    mappings: dict[str, list[str]] = field(default_factory=dict)

    def applies(self, level: int | None) -> bool:
        """OTCC levels are cumulative: Level 1 (most critical) applies everything."""
        return level is not None and level <= self.max_level


def _load(path: Path):
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _levels_ok(levels: list[int]) -> int:
    expected = list(range(1, max(levels) + 1))
    if sorted(levels) != expected:
        raise ValueError(f"levels must be 1..N, got {levels}")
    return max(levels)


def load_rows() -> list[Row]:
    catalog = _load(UPSTREAM / "otcc.yaml")
    arabic = _load(DATA / "arabic.yaml")
    guidance = _load(DATA / "guidance.yaml")["evidence"]
    official = _load(UPSTREAM / "official.yaml")["mappings"]
    inferred = _load(UPSTREAM / "inferred.yaml")["mappings"]
    sources = {"official": official, "inferred": inferred}

    rows: list[Row] = []
    for dom in catalog["domains"]:
        for sub in dom["subdomains"]:
            ev = guidance[sub["id"]]
            for ctrl in sub["controls"]:
                items = [(ctrl, "main", bool(ctrl.get("subcontrols")))]
                items += [(sc, "sub", False) for sc in ctrl.get("subcontrols", [])]
                for item, kind, has_sub in items:
                    cid = item["id"]
                    maps = {}
                    for key, src, fw, _ in MAPPING_COLUMNS:
                        maps[key] = list(sources[src].get(cid, {}).get(fw, []) or [])
                    rows.append(Row(
                        id=cid,
                        kind=kind,
                        domain_id=dom["id"],
                        domain_en=dom["name"],
                        domain_ar=arabic["domains"][dom["id"]],
                        subdomain_id=sub["id"],
                        subdomain_en=sub["name"],
                        subdomain_ar=arabic["subdomains"][sub["id"]],
                        title_en=item["title"],
                        title_ar=arabic["controls"][cid],
                        max_level=_levels_ok(item["levels"]),
                        has_subcontrols=has_sub,
                        evidence_en=ev["en"],
                        evidence_ar=ev["ar"],
                        mappings=maps,
                    ))
    return rows


def domains(rows: list[Row]) -> list[tuple[str, str, str]]:
    seen: dict[str, tuple[str, str, str]] = {}
    for r in rows:
        seen.setdefault(r.domain_id, (r.domain_id, r.domain_en, r.domain_ar))
    return list(seen.values())


def subdomains(rows: list[Row]) -> list[tuple[str, str, str, str]]:
    seen: dict[str, tuple[str, str, str, str]] = {}
    for r in rows:
        seen.setdefault(r.subdomain_id, (r.subdomain_id, r.domain_id, r.subdomain_en, r.subdomain_ar))
    return list(seen.values())
