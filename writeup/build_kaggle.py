"""Turn writeup/WRITEUP.md into the text pasted into Kaggle: hosted picture addresses, no repeated title."""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent


def kaggle_text(source: str, hosted: dict[str, str]) -> str:
    """Swap each local picture for its hosted address and drop the title Kaggle already shows."""
    body = source.split("\n", 3)[3].lstrip()
    text = re.sub(r"\]\(\.\./figures/([^)]+)\)", lambda m: f"]({hosted[m[1]]})", body)
    if "../figures" in text or text.count("![") != 7:
        raise ValueError("a picture was not swapped")
    return text


if __name__ == "__main__":
    hosted = json.loads((HERE / "hosted.json").read_text(encoding="utf8"))
    text = kaggle_text((HERE / "WRITEUP.md").read_text(encoding="utf8"), hosted)
    (HERE / "KAGGLE.md").write_text(text, encoding="utf8", newline="\n")
    print(len(text.split()), "words", text[:80])
