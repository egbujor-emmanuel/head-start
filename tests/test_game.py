"""The packed game must be one file, ask nothing of the network, and quote the same numbers as results/."""
import json
import re
from pathlib import Path

from headstart.build_game import build


def test_packed_page_is_whole_and_matches_results():
    page = build().read_text(encoding="utf-8"); r = json.loads(Path("results/race.json").read_text())
    assert not re.search(r"\{\{[A-Z0-9_]+\}\}", page)
    assert not re.search(r"""(?:src|href)=["']?https?:|url\(\s*["']?https?:|fetch\(|XMLHttpRequest|sendBeacon""", page)
    assert f"{r['men']} NFL edge rushers" in page and f"{r['lead after 1.0 s, inches']:.0f} inches" in page
    data = json.loads(re.search(r"const NFL = (\{.*?\});", page).group(1))
    assert data["guess"] == r["yards upfield each tenth"]["coin flip"] and data["know"] == r["yards upfield each tenth"]["near sure"]


def test_head_start_in_seconds_and_inches_agree():
    r = json.loads(Path("results/race.json").read_text()); g, k = (r["yards upfield each tenth"][n] for n in ("coin flip", "near sure"))
    assert abs((k[10] - g[10]) * 36 - r["lead after 1.0 s, inches"]) < .1
    s = r["head start in seconds, to the spot he reaches in 1.0 s when guessing"]; when = 10 - s * 10
    assert abs(k[int(when)] + (k[int(when) + 1] - k[int(when)]) * (when % 1) - g[10]) < .005
