# Head Start on the web: design rules

**Subject:** electric football, the tabletop game where moulded plastic players buzz across a painted metal field.
**Audience:** club analysts and coaches judging the entry, and anyone sent the link. **Job of the first screen:** let them play within ten seconds.

**One idea:** the whole site is one toy field in real 3D. The numbers painted on it are the chance of a pass, 0 in the Run end zone to 100 in the Pass end zone. A coin flip is played on the 50. Scrolling only moves the camera.

| Token | Value | Use |
|---|---|---|
| Turf, mown | #1d6140, #236d48 | the field, which fills every screen; all text sits on it |
| End zone | #144a30 | Run and Pass, solid control bars |
| Paint | #ffffff | lines, numbers, text, the offense |
| First-down yellow | #ffd23c | what he knows. Nothing else is ever yellow |
| Ink | #14231b | text on white or yellow |
| Field text, quiet | #cfe3d7 | secondary text on turf, 5.0:1 or better |

**Guessing and knowing never rest on colour alone:** the guessing player is clear plastic, the knowing one is solid.
**Type:** Saira Semi Condensed 500 and 700. Headline 40px at most. Sentence case. No labels above headings, no all caps, no arrows on links.
**Layout:** text on the field, left aligned, one column of words and the scene beside it. No cards, no shadows on panels, no gradients.
**Motion:** the visitor causes it: the snap, the scroll, the pick. Players buzz slightly while they travel, as the toy does. Reduced motion shows end states and turns smooth scrolling off.
**Boldness is spent on** the plastic players. Everything else is paint.
**Parts from 21st.dev:** Number Scrub by aadixc0de (chance and week controls), Animate Digits by unlumen (live readings). Structure and behaviour kept, look replaced by these tokens.
**Real numbers only:** group averages from `results/race.json`, and opponent counts from public records (`headstart/public_page.py`).
