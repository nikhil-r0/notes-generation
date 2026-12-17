"""Guard against script drift between canonical skill scripts and workspace scripts."""

from __future__ import annotations

from pathlib import Path
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_SCRIPTS = REPO_ROOT / ".agents" / "skills" / "exam-notes-generator" / "scripts"
BDA_SCRIPTS = REPO_ROOT / "bda" / "scripts"


def _overlapping_scripts() -> list[str]:
    skill_names = {p.name for p in SKILL_SCRIPTS.glob("*.py")}
    bda_names = {p.name for p in BDA_SCRIPTS.glob("*.py")}
    return sorted(skill_names | bda_names)


@pytest.mark.parametrize(
    "filename",
    [
        pytest.param(
            "crop_figures.py",
            marks=pytest.mark.xfail(strict=True, reason="remove after crop_figures consolidation (Step 5)"),
        ),
        pytest.param(
            "check_depth.py",
            marks=pytest.mark.xfail(
                strict=True,
                reason="kept pending user review of 4 bda/sections pass->fail flips (hard stop rule)",
            ),
        ),
        *[
            name
            for name in _overlapping_scripts()
            if name not in {"crop_figures.py", "check_depth.py"}
        ],
    ],
)
def test_no_duplicate_script_in_bda(filename: str):
    in_skill = (SKILL_SCRIPTS / filename).exists()
    in_bda = (BDA_SCRIPTS / filename).exists()
    assert not (in_skill and in_bda), (
        f"Duplicate script '{filename}' exists in both skill scripts and bda/scripts/"
    )
