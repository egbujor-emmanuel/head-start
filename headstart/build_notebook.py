"""Assemble the public notebook from the very files this study runs on, so the two can never differ."""
from __future__ import annotations

import base64
from pathlib import Path

import nbformat as nbf

OUT = Path("notebook/head-start.ipynb")
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell


def module(path: str) -> nbf.NotebookNode:
    """The file itself, folded away on Kaggle so that a reader sees the findings first and opens the code when wanted."""
    return hidden(code(f"%%writefile {path}\n" + Path(path).read_text(encoding="utf-8").rstrip()))


def packed(paths: list[Path]) -> nbf.NotebookNode:
    body = ",\n".join(f'    "{p.as_posix()}": "{base64.b64encode(p.read_bytes()).decode()}"' for p in paths)
    cell = code("# The typeface used in the charts and the game (Saira Semi Condensed, SIL Open Font License), packed so nothing is downloaded.\nimport base64\nFILES = {\n"
                + body + "\n}\nfor name, data in FILES.items():\n    Path(name).parent.mkdir(parents=True, exist_ok=True)\n    Path(name).write_bytes(base64.b64decode(data))")
    return hidden(cell)


def hidden(cell: nbf.NotebookNode) -> nbf.NotebookNode:
    cell.metadata["_kg_hide-input"] = True
    return cell


SETUP = '''import base64
import shutil
import subprocess
import sys
from pathlib import Path

import sklearn
from IPython.display import HTML, display

try:
    import duckdb
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "duckdb"], check=True)
for folder in ("headstart", "tests", "results", "figures", "data/pq", "game/vendor"):
    Path(folder).mkdir(parents=True, exist_ok=True)
Path("headstart/__init__.py").touch()
RAW = next(p.parent for root in ("/kaggle/input", "raw") if Path(root).exists() for p in Path(root).rglob("combine_tracking.csv"))


def run(*step):
    """Run one step in its own process, show what it says, and stop the notebook if it fails."""
    done = subprocess.run([sys.executable, "-W", "ignore", "-m", *map(str, step)], capture_output=True, text=True)
    print(done.stdout.strip())
    if done.returncode:
        raise RuntimeError(done.stderr[-3000:])


def show(name, alt, width=None):
    """Show a figure with a description for screen readers."""
    data = base64.b64encode(Path("figures", name).read_bytes()).decode()
    size = f' width="{width}"' if width else ""
    display(HTML(f'<img src="data:image/{Path(name).suffix[1:]};base64,{data}" alt="{alt}"{size} style="max-width:100%">'))


print("Contest files:", RAW, "| scikit-learn", sklearn.__version__)'''


def cells() -> list[nbf.NotebookNode]:
    fonts = sorted(Path("headstart/fonts").glob("*.ttf")) + sorted(Path("game/vendor").glob("*.woff2"))
    return [
        md("# Head Start: what knowing a pass is coming is worth in Combine speed\n\n"
           "**Counted in yards per second, an edge rusher who can tell a pass is coming starts as if he were 0.33 yards per second faster at the Combine** (90% range 0.13 to 0.57, from the choice of men alone).\n\n"
           "- All 25 men with enough rushes of both kinds start quicker on near-sure passes than on coin-flip downs, by 0.37 yards per second on average.\n"
           "- That head start repeated almost exactly in preseason and playoff games. The price itself is a regular-season estimate, and it depends on how the tackles' own gain is taken away; section 5 shows both ends.\n"
           "- Offenses have habits that last from game to game, and edge rushers show no sign of using them. Section 7 turns those habits into one page per opponent.\n\n"
           "Short on time? Go to **section 6** for the race, **section 7** to pick an opponent and test the page, or **section 8** to try it on yourself.\n\nThis notebook rebuilds every number and figure in the writeup from the contest files alone, in a few minutes. "
           "It writes each step to a small file, runs it, and shows what it found.\n\n"
           "1. Read the contest files\n2. How sure was it a pass?\n3. One row per man and play\n4. The locked test\n5. The price in Combine speed\n6. The figures and the race\n7. The Tuesday job\n8. Try it yourself"),
        code(SETUP), packed(fonts),
        md("## 1. Read the contest files\nThe tracking files are large, so we keep only the columns we use."),
        module("headstart/unpack.py"), code("run(\"headstart.unpack\", RAW)"),
        md("## 2. How sure was it a pass?\nWe estimate the odds of a pass from what everyone in the stadium can see before the snap: down, distance, field position, score, clock, win probability, and whether the offense is in shotgun or hurrying. "
           "A game never helps to estimate its own odds. Preseason and playoff games get odds from a model that has only seen the regular season.\n\nThis recipe was locked before the test, and it only knows shotgun or not. The files also name the exact formation, and it matters: from pistol a pass comes 39% of the time, from other shotgun looks far more often. So we keep a second set of odds that knows the formation (`p_form`). The coach's checks in section 6 show the head start is the same with it, and the opponent page in section 7 is built on it.\n\n"
           "Everything below counts in **doublings** of those odds. From a coin flip, three doublings make a pass 8-in-9 sure.\n\n"
           "## 3. One row per man and play\nEdge rushers and tackles, with their speed 0.5 s and 1.0 s after the snap. Men already moving, men dropping into coverage and plays wiped out by penalty are left out."),
        module("headstart/own_games.py"), code("run(\"headstart.own_games\")"),
        md("## 4. The locked test\nEach man is compared with himself in the same game, with his line-up spot and the shotgun held fixed. Ranges come from resampling men.\n\n"
           "Everything was first found in the **regular season**. The code and the pass marks were then fixed, and the test was run once on **preseason and playoff games**, whose speeds had not been looked at. That run used a newer scikit-learn (1.9.1). This notebook runs the same code on the version Kaggle carries (1.6.1), which shifts the odds a little: edge rushers on passes were at 0.119 and 0.125 then, and are at 0.118 and 0.126 here. All three verdicts are the same. Three things had to hold after Holm's correction:\n\n"
           "- **H1** edge rushers start quicker on likely passes, when it is a real pass\n- **H2** they also do it when the play turns out to be a run\n- **H3** the change is larger than for tackles, who know the play"),
        module("headstart/test_price.py"), module("headstart/test_unseen.py"),
        md("Before trusting the test on real plays, we plant known answers in made-up plays and check that it finds them, and that it finds nothing when nothing is planted."),
        module("tests/test_unseen.py"), code("run(\"pytest\", \"-q\", \"-p\", \"no:cacheprovider\", \"tests/test_unseen.py\")"),
        code("run(\"headstart.test_unseen\", \"regular\")"), code("run(\"headstart.test_unseen\", \"unseen\")"),
        md("All three passed, but read the parts. Passes repeated almost exactly. On **runs alone** the gap over tackles did not repeat (+0.007), so H3 is carried by passes. Section 6 returns to the runs, and nothing in the writeup rests on them."),
        md("## 5. The price in Combine speed\nHow much faster would a man have to be at the Combine to start as well while guessing? We divide what knowing adds, beyond what it adds for tackles, by the game speed that goes with 1 yd/s of **tracked top speed in the Combine 40-yard dash**.\n\n"
           "One choice was changed after the locked test: the test took men *listed* as DE or OLB, and some of them mostly line up inside. The price uses snaps where he **lined up on the edge**. With listed positions the price is about half as large; both are shown. The choice that matters most is the tackles. In yards per second they gain less than rushers, but they are slower at that moment, and as a share of their own speed they gain as much. Counted that way no price is left (-0.08). Take nothing away for them and it is 0.96. "
           "In preseason and playoff games alone the Combine link did not show up, so the price is a regular-season estimate. So that no choice is hidden, we try 576 ways of counting. In 292 of them the Combine measure has no sure link to game speed, so there is no price; that includes every way that uses our sensor reading one second into the 40, which was too noisy (the league's own 10-yard split does go with game starts). The other 284 are plotted."),
        module("headstart/price.py"), code("run(\"headstart.price\")"),
        md("## 6. The figures and the race"),
        module("headstart/figures.py"), code("run(\"headstart.figures\")\nshow(\"1_men.png\", \"Each of 25 edge rushers starts quicker on near-sure passes than on coin-flip downs\", width=820)\n"
                                                "show(\"2_knowing.png\", \"Speed gained per doubling of the pass odds, edge rushers and tackles, regular season and unseen games\", width=820)\n"
                                                "show(\"3_price.png\", \"Tracked Combine top speed against speed one second after the snap for 31 edge rushers, with the price marked\", width=820)\n"
                                                "show(\"4_choices.png\", \"The price when one choice at a time is changed\", width=820)\n"
                                                "show(\"4_ways.png\", \"The price counted 284 ways, smallest to largest, with the headline 47th smallest\", width=820)"),
        md("**What a line coach would ask.** Is it only the down, the formation, the width, the hurry-up? Does the league's own get-off time agree? Are the runs just draws? Which Combine numbers go with game starts, and does one man carry the price?"),
        module("headstart/checks.py"), code("run(\"headstart.checks\")"),
        module("headstart/pair.py"), module("headstart/race.py"), code("run(\"headstart.race\")\nshow(\"0_race.gif\", \"Animated race of 25 edge rushers, each against himself: near-sure passes against coin-flip downs\")"),
        md("## 7. The Tuesday job\nFirst the call sheet: which downs hand an edge rusher a head start, whoever the opponent is. His starts are on real passes; the chance of a pass is over every regular-season snap in that situation."),
        module("headstart/sheet.py"), code("run(\"headstart.sheet\")\nshow(\"5_call_sheet.png\", \"Inches gained or lost after one second in thirteen situations\", width=820)"),
        md("**What rushers leave behind.** A habit is how much more or less often an offense passes than others would at the same down, distance, score and exact formation. Each habit comes from that offense's earlier games only, and a habit seen on 50 snaps counts for half. (We looked at 25, 50 and 100; the finding is the same.) "
           "Two questions follow. Is the habit still there in the next game? And does the same man start on it, the way he starts on the situation?\n\nThis was found after the locked test. The playoffs agree that the habits last. They hold too few rushes (720) to say whether rushers use them there. Season by season the gap between the two is only clear on its own in 2025, and the range leaves room for a little use, so read it as \"no sign that they do\".\n\nHow good is the page? Two yardsticks help. If habits were only noise it would beat the situation alone in 40% of weeks, and if every habit were exactly true in 59%; it does so in 59%. It also beats a plain tendency sheet, the offense's own pass rate in each look. The hardest rival is simpler: one number for how much more or less the whole offense passes than others would. It misses by 1.44 passes against the page's 1.42, and the page beats it in only 51% of weeks. So most of the gain in the count is the offense's overall lean, and what the page adds is which looks to play as run and which as pass. The baseline odds learn from all three seasons, so we repeat the test with odds from earlier seasons only, and the habits last there too."),
        module("headstart/habits.py"), code("run(\"headstart.habits\")\nshow(\"6_habits.png\", \"Habits from earlier games against the next game, and what moves a rusher's start\", width=820)"),
        md("### Pick an opponent\nChoose any 2025 offense and slide to any week from the fifth. The habits come only from the games before it. Then press the button to see what they really called."),
        hidden(module("game/sheet_template.html")), hidden(module("game/vendor/gsap.min.js")), module("headstart/build_page.py"),
        code("import html\nimport warnings\nwarnings.filterwarnings(\"ignore\", message=\"Consider using IPython\")\n\n\nFIT = \"new ResizeObserver(() => this.style.height = this.contentDocument.body.offsetHeight + 40 + 'px').observe(this.contentDocument.body)\"\n\n\ndef live(path, title, height, fit=False):\n    \"\"\"Show a finished page inside the notebook. With fit, the frame grows with the page, so it never scrolls inside itself.\"\"\"\n    page = html.escape(Path(path).read_text(encoding=\"utf-8\"), quote=True)\n"
             "    grow = f' onload=\"{FIT}\"' if fit else \"\"\n    display(HTML(f'<iframe title=\"{title}\" srcdoc=\"{page}\" style=\"width:100%;height:{height}px;border:0\" allow=\"clipboard-write\"{grow}></iframe>'))\n\n\nrun(\"headstart.build_page\")\nlive(\"game/opponent_page.html\", \"The opponent page\", 1140, fit=True)"),
        md("**Two ideas we tested and do not lean on.** Ranking offenses by how much warning they give looks useful until the score is held fixed: teams that trail must throw. And passing from under center on 1st and 10 slows the rusher's start without a sign of fewer pressures, on 172 rushes."),
        module("headstart/tuesday.py"), code("run(\"headstart.tuesday\")"),
        md("**Two smaller checks.** The pair of plays that opens the writeup, picked by rule from 2025, with the same formation and receiver set (one game is left out of the search, out of respect), and third-and-10-or-more against shorter third downs that were just as sure to be passes: the same man in the same season, with the odds held fixed. We noticed the second one after looking at the call sheet, so read it as a question for the film room. It is there in 2023, 2025 and the unseen games, and not in 2024."),
        module("headstart/long_third.py"), code("run(\"headstart.long_third\")"),
        md("**What a quicker start goes with.** Two counts, the same man in the same game. First, with the odds, down, distance and spot held fixed: how many more pressures per 100 rushes go with each extra yard per second? Second, how many more come with the full jump from a coin flip to 8 to 1, which carries everything else about the situation with it?"),
        module("headstart/value.py"), code("run(\"headstart.value\")"),
        md("## 8. Try it yourself\nSix snaps, about ten seconds. Half the time you know what is coming and half the time you guess. Then race your own head start against the NFL's."),
        hidden(module("game/template.html")), module("headstart/build_game.py"),
        code("run(\"headstart.build_game\")\nlive(\"game/head_start.html\", \"Head Start, the reaction game\", 760)"),
        code("# The contest data is not ours to pass on, so its working copies do not stay in the notebook's output.\nshutil.rmtree(\"data/pq\")\nprint(\"Working copies of the contest data removed.\")"),
    ]


if __name__ == "__main__":
    nb = nbf.v4.new_notebook(cells=cells(), metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}})
    nbf.validate(nb); OUT.parent.mkdir(exist_ok=True); nbf.write(nb, OUT); print(OUT, round(OUT.stat().st_size / 1024), "KB", len(nb.cells), "cells")
