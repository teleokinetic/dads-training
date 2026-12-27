# Dad's Training

A phone workout app: a short home routine and two gym days. Static web app, no build step, no server. Live at https://teleokinetic.github.io/dads-training/ and meant to be added to an iPhone Home Screen.

- `program.js`: the exercises, sets, cues and goals. Edit this to change the program. Keep each `id` stable, because saved history hangs on it. A move without a `clip` is fine.
- `app.js`: everything else. Opening, home, session sheet, progress, settings.
- `styles.css`: look and motion. Light and dark.
- `sw.js`: offline copy.
- `clips/`: one `.mp4` loop, `.jpg` first frame and `.webp` row picture per move. Swap in filmed clips under the same names.
- `figure-source/`: the small renderer that drew the loops (`go.py` renders, `moves.py` holds the poses).
- `tests/check.py`: logging, saving and layout checks.

## Rules

- His data lives only on his phone, in `localStorage` under `dad-state-v1`. Never rename the key or change the saved shape without converting what is already there.
- To ship: bump `VERSION` in `app.js` and `CACHE` in `sw.js` together, then push to `main`.
- The "Preview: fill in sample weeks" button shows only when the app is not on github.io or localhost.

## Saved shape

`{ v, log: [{ d: 'YYYY-MM-DD', day: 'home'|'a'|'b', moves: { id: { r: [reps…], w?: lb } } }], goals: { id: 0–3 }, theme, active }`

## Run it

`python3 -m http.server 8123`, then open http://localhost:8123
