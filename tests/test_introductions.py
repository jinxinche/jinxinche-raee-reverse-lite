"""The eight human-language introductions stay tied to the English record.

These tests send no network request and need no key.
"""

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
INTRODUCTIONS = (
    "README.zh-CN.md",
    "README.zh-TW.md",
    "README.ja.md",
    "README.ko.md",
    "README.es.md",
    "README.fr.md",
    "README.de.md",
    "README.pt.md",
)
MARKERS = (
    "savings_percent",
    "null",
    "stable_improvement",
    "false",
    "27473.58597946167",
    "0.9475223614074023",
    "0.652379288319424",
    "3023374827d2c3fff64bb9dd64bf68e0e9eec874f7e7b29b3cb2adfd41a1576c",
    "wall-clock deadline reached",
    "docs/DELIVERY.md",
)


def test_readme_links_the_eight_introductions():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    assert "## 简述" in readme
    for name in INTRODUCTIONS:
        assert f"]({name})" in readme
        assert (REPO / name).is_file()


def test_introductions_keep_recorded_claims_and_do_not_add_a_savings_figure():
    for name in INTRODUCTIONS:
        text = (REPO / name).read_text(encoding="utf-8")
        for marker in MARKERS:
            assert marker in text, name
        assert "stable_improvement` is true" not in text
        assert "stable_improvement` stays true" not in text
        assert "savings_percent` is 0" not in text
