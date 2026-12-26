"""Pack the reaction game into one file with no outside requests. Its NFL numbers come from results/race.json."""
from __future__ import annotations

import base64
import json
from pathlib import Path

GAME = Path("game")


def build() -> Path:
    r = json.loads(Path("results/race.json").read_text())
    seconds, curves = r["head start in seconds, to the spot he reaches in 1.0 s when guessing"], r["yards upfield each tenth"]
    font = lambda w: base64.b64encode((GAME / f"vendor/saira-semi-condensed-latin-{w}-normal.woff2").read_bytes()).decode()
    fill = {"FONT500": font(500), "FONT700": font(700), "GSAP": (GAME / "vendor/gsap.min.js").read_text(encoding="utf-8").replace("</script", "<\\/script"),
            "MEN": str(r["men"]), "NFL_S": f"{seconds:.2f}", "NFL_IN": f"{r['lead after 1.0 s, inches']:.0f}",
            "DATA": json.dumps({"guess": curves["coin flip"], "know": curves["near sure"], "seconds": round(seconds, 4)})}
    page = (GAME / "template.html").read_text(encoding="utf-8")
    for name, value in fill.items():
        if "{{" + name + "}}" not in page:
            raise ValueError(f"template has no slot {name}")
        page = page.replace("{{" + name + "}}", value)
    out = GAME / "head_start.html"
    out.write_text(page, encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    out = build(); print(out, round(out.stat().st_size / 1024), "KB")
