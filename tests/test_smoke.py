"""A place to start. Replace these with tests for your own part.

Arjun reads your tests when he reviews. He will notice if there are none.
"""

from pathlib import Path

from gearshift import shared


def test_roots_go_largest_first():
    assert shared.sorted_roots([0.5, 2.0]) == [2.0, 0.5]


def test_the_catalogue_has_gearboxes():
    lines = Path("data/gearboxes.csv").read_text(encoding="utf-8").splitlines()
    assert lines[0] == "gearbox,name,ratios"
    assert len(lines) > 30
