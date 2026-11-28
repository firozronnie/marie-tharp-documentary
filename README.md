# Marie Tharp — documentary test (Vox-style, real photos only)

**54 seconds, 1620 frames, 1080×1920, 30 fps, no voice.**

The woman who mapped the ocean floor and proved continental drift.
English. Real event, real photos and maps only — nothing invented, no AI
images. Built to the "lakh taka" bar.

## The video

12 shots, hard cuts every 2–6 s, slow camera glide inside every shot
(push-in, pan, pull-out). Every shot = photo/map + label/evidence card +
source credit on screen — the screen is never bare.

| Shot | Time | What |
| --- | --- | --- |
| 1 | 0–4 s | The 1957 Atlantic map — the ocean floor has mountains |
| 2 | 4–8 s | Marie Tharp aboard USNS Kane, 1968 — she saw them first |
| 3 | 8–13 s | USNS Kane — women were barred from the ships, 1952 |
| 4 | 13–18 s | Fathometer record — she mapped it from soundings |
| 5 | 18–23 s | Drafting table + wall maps — six profiles, one strange valley |
| 6 | 23–27 s | Ridge close-up — a rift valley split the ridge |
| 7 | 27–32 s | Her face — "Girl talk," her boss said |
| 8 | 32–37 s | Seismicity map — the earthquakes lined up (the proof) |
| 9 | 37–42 s | Title block — her name is on the map, 1957 |
| 10 | 42–47 s | World Ocean Floor 1977 — 40,000 miles of ridge |
| 11 | 47–51 s | Verdict card — what she proved |
| 12 | 51–54 s | Credits — all sources |

## Sources (all Wikimedia Commons, public domain / CC0)

- Photographs aboard USNS Kane, 1968 — Lamont-Doherty Earth Observatory
- Physiographic Diagram of the Atlantic Ocean — Heezen & Tharp, 1957
- World Ocean Floor — Heezen & Tharp, 1977
- Seismicity of the Earth 1960–1980 — Espinosa, Rinehart & Tharp — Library of Congress
- Painting of the World Ocean Floor map — Heinrich Berann, 1977
- "Girl talk" — Columbia Magazine / Smithsonian
- Facts: Columbia Magazine, Smithsonian, National Geographic, GSA

Full research: `STAGE1-RESEARCH.md`.

## How it is built

- `plates.py` — bakes every shot into one 1152×2048 plate with PIL:
  photo/map + paper frame + yellow label/arrow + navy story band +
  white evidence card + source credit. Run it, then read the plates.
- `src/` — pure Remotion 2D, zero three.js, zero 3D geometry.
  `MarieTharpFull.tsx` crossfades plates, glides the camera
  (`src/scene/camera.ts`), staggers the verdict lines in shot 11.
- `plates/` — the 12 baked plates (the only image assets the render needs).
- `photos/` — the raw source downloads (gitignored, not pushed).

## Render

```bash
npm ci
npm run render   # -> out/marie-tharp-full.mp4
```

Or push to GitHub — the Actions workflow renders and commits the mp4
back to `out/marie-tharp-full.mp4`.
