# flat-hands
Hands and arms for flat 2D films in SVG, from the Reel "Secukupnya" (the five holds were approved by Rega, 2026-12-28).
- `holds.py`: jar, spoon, pinch (closed and open), knife, hand on the food, hand round a glass or jug. Each says where the wrist is.
- `armcheck.py`: run before every render. Stops the build when an arm is too short, stretched, off the shoulder, or has its elbow on the face. It imports the film's own `film.py`, `kit.py`, `rig.py`, `timeline.py`: adjust the body and head numbers to the new people.
- `holdcheck.py`: one close-up picture for every hold. Look at shoulder, elbow, wrist and fingers together.
- `hand_draw.py`: the drawings that follow the palm rule (flat back or palm, table, fist from the back (the thumb behind, only its tip coming round), pinch from the edge and from the back, paper held up, hanging edge, wrap, laced hands). Sides come from `../pose-map/handside.py`.
- `holds_example.py`: the HOLDS table. Copy it per film. `python3 holds_example.py` writes `hand-proof.svg` (`hand-proof.png` is one rendering of it).
- `palmcheck.py`: run before every render. `python3 palmcheck.py <your holds file>` stops on a wrong side, thumb, fingertips on a back view, a lone finger, a thumb painted across the back of a hand or a wrist bent more than 30 degrees. `python3 palmcheck.py --self-test` proves it refuses the old mistakes.

**Start and end with `../arm-body/`**: `suggest.py` before drawing (elbow, palm, thumb), `naturalcheck.py` before rendering. `palmcheck.py` only knows if the drawing agrees with its row, not if the row is natural.

`serve()` holds a serving fork: palm to us, thumb on top. Lay the handle along `SERVE`. A small gap can show under the thumb.

`offer()` gives, takes or puts up a flat thing: palm to us, thumb on top and in front, fingers behind it. The thing starts at `OFFER`. Use it, not `pinch()`: palm down looks awkward there (Rega, 2026-12-31).
