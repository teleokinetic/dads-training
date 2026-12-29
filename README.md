# Dad's Training

A phone workout app: a short home routine, two gym days and a cardio page. Static web app, no build step, no server. Live at https://teleokinetic.github.io/dads-training/ and meant to be added to an iPhone Home Screen.

- `program.js`: the exercises, sets, cues and goals. Edit this to change the program. Keep each `id` stable, because saved history hangs on it. A move without a `clip` is fine. The day called `cardio` is special: each move is a machine, `reps` is the minutes it starts at, and it counts as cardio, not as a gym or home day. A gym day's `weekday` (0 Sunday to 6 Saturday) decides which one home offers next; its `name` says the day too, so change them together.
- `app.js`: everything else. Opening, home, session sheet, missed days, progress, settings, automatic backup.
- `styles.css`: look and motion. Light and dark.
- `sw.js`: offline copy. The app always opens from it, whole versions only. A new version downloads in the background and is used at the next launch, or when he comes back to the app on home. A new `clip` also goes in its `CLIPS` list.
- `clips/`: one `.mp4` loop, `.jpg` first frame and `.webp` row picture per move. Swap in filmed clips under the same names.
- `figure-source/`: the small renderer that drew the loops (`go.py` renders, `moves.py`, `new.py`, `walk.py`, `upper.py` and `cardio.py` hold the poses; `cardio.py <folder>` renders its own).
- `tests/check.py`: logging, saving and layout checks. `tests/reliability.py`: one test for every bug found since. Both run in Chrome's and Safari's engines, on `tests/program-fixture.js` (his first program) so they don't break when `program.js` changes. A test that sets `site.program = None` uses the real one.

## Rules

- His data lives only on his phone, in `localStorage` under `dad-state-v1`. Never rename the key or change the saved shape without converting what is already there.
- To ship: bump `VERSION` in `app.js` and `CACHE` in `sw.js` together, run both test files, then push to `main`. If they don't match, a test fails.
- Adding, removing or changing a move is safe while he has a session open: it picks up the new moves and keeps his ticks.
- The "Preview: fill in sample weeks" button shows only when the app is not on github.io or localhost.

## Saved shape

`{ v, log: [{ d: 'YYYY-MM-DD', day: 'home'|'a'|'b'|'cardio', moves: { id: { r: [reps…], w?: lb } } }], goals: { id: 0–3 }, theme, text, active, parked }`

- For cardio, `r` holds one number, the minutes.
- `text` is `phone` when Text size is set to Match iPhone. The size comes from the `-apple-system-body` font (17 is normal) and is capped at 1.5 times. In `styles.css`, write new font sizes as `calc(16px*var(--t))`, or `var(--h)` for headings and numbers.
- `active` is the session on screen: `{ day, on: a past day he picked (only when he did), d: day started, last: time of last tap, moves: { id: { w, n, r } } }`. `parked` holds any other open sessions, by day. Data from 1.0.0 has no `parked` or `d` and opens as it is.
- `dad-state-v1-good`: automatic last good copy, written at launch and after every finished session. Used if the main one can't be read.
- `dad-state-v1-bad`: the last three unreadable copies. "Copy a backup" includes them.
- `dad-state-v1-before`: what the last restore replaced.
- `dad-state-v1-backup`: the automatic backup's address, key and last result. Set by pasting a code in Settings. **Never put a code in this repo, it is public.**
- A session left open files itself after 10 idle hours, or 3 if it's already the next day, under the day he started it.

## Backup

After every finished session, and at the next open if there was no signal, his log goes to the Gym Sync script in Tanner's Google account (`drive-sync/Code.gs` in the `strength-rebuild` repo, app id `dad`). The script keeps it in Google Drive and copies it to a private GitHub repo. A phone with less history than the backup takes the missing sessions in instead of overwriting it, which is also how a new phone gets everything back: paste the code, done.

## Run it

`python3 -m http.server 8123`, then open http://localhost:8123 in a private window (the offline copy would keep showing you the old files otherwise).

Tests: `pip install playwright && playwright install webkit`, with Google Chrome installed, then `python3 tests/check.py && python3 tests/reliability.py`
