# pickle_lab pickleball site

Static bilingual (KO/EN) site served by GitHub Pages from the repo root (main branch).

Read HANDOFF.md first: current status, pending tasks and unconfirmed assumptions. Reply to the owner in Korean.

- Source of truth: `_build/data.json` (courts, public courts, clubs). English text: `_build/en_data.py` (EN for courts, CLUB_EN for clubs outside Seoul and guest clubs, CLUB_PROG_EN for guest clubs, EXTRA_EN for foreign/surface/space notes). Map page template: `_build/template.html`.
- Never hand-edit generated files in the root (index.html, en/, courts/, clubs/, events/, guide/, region/, updates.html, contact.html, sw.js, manifest.webmanifest, robots.txt, sitemap.xml, favicon.ico, assets/). Edit `_build/` and run `cd _build && python3 build.py`.
- Every place in data.json (except clubs) needs an EN entry, and the build asserts this. Adding a club outside Seoul needs a CLUB_EN entry and a place in the CITY list in build.py. A club with "guest": true shows on the EN map and needs CLUB_EN and CLUB_PROG_EN entries. A place with foreign, surface or space needs the same keys in EXTRA_EN (the build asserts both).
- Optional "nearest_station" on a place ({name_ko, name_en, line, line_en, exit, walk_min, verified}) shows only when verified is true; put in only values the owner checked.
- Club pages (clubs/, en/clubs/ for guest clubs) never show phone numbers: the build strips them (owner 2026-12-11: public channels only).
- Every place needs "checked" (YYYY-MM-DD). When you change a place, update "checked" and add an entry to `_build/changes.json` (date, ids, ko, en); a new place also gets "added". changes.json text is public on the updates page: write only the result a visitor sees, in one short sentence; never sources, how it was checked, operator-supplied info, internal reasons or work counts (owner 2026-12-18). An entry with "hide": true keeps page dates but is not shown; use it for changes that mean nothing to visitors. Schedules go in `_build/events.json` only with a source.
- Writing rules: never use the middle dot character (the build fails on it). Do not invent facts; unknown values are "확인 필요" / "Not confirmed". No AI or Claude marks visible to readers.
- Owner: Instagram @pickle.lab.korea (https://www.instagram.com/pickle.lab.korea/); "pickle_lab" stays as the site brand name. Commit as `-c user.name="pickle_lab" -c user.email="dwsy2359-byte@users.noreply.github.com"`.
- Open play board: settings in `_build/openplay.json` (Supabase URL, publishable key, board courts; never a secret key), database in `supabase/schema.sql`, scripts `_build/op.js` and `_build/op-admin.js`. Never put nicknames or bank accounts in static pages, data.json or GA4.
- After pushing, check the Pages deploy: `gh api repos/dwsy2359-byte/pickleball_korea/actions/runs --jq '.workflow_runs[0] | .status+" "+.conclusion'`.
