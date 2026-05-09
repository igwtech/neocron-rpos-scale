# Changelog

## [0.2.0] — 2026-05-09

Added Phase 2B: pre-compensated `rpos.ini` window positions for use with
`neocron-rpos-bitmap-scale`'s 1.2x matrix-based HUD scaling.

The bitmap-scale addon enlarges HUD geometry around the screen centre via
NDC matrix override. Without compensation, windows the user positioned near
edges (e.g. config window at X=1369 on a 1920-wide screen) get pushed
further out by the scale and end up off-screen. This addon now ships an
rpos.ini whose X/Y values are pre-divided by the scale around the centre
— after the in-engine matrix scale they land back at the original
on-screen positions but 1.2x larger.

### Added

- `tools/scale-rpos.py` — applies inverse-scale-around-centre transform to
  rpos.ini X/Y values, with screen-bounds clamping. Takes
  `--resolution WxH` and `--scale FLOAT`. Source preserved at
  `ini/rpos.ini-source`.
- Default `ini/rpos.ini` shipped is for **1920×1080 + scale 1.2x**.
- `addon.json` now lists rpos.ini in `files[]` and `expects[]`.

### Caveats

- The default rpos.ini was generated from a snapshot of the user's actual
  positions — sites running other resolutions should regenerate via
  `python3 tools/scale-rpos.py --resolution 2560x1440 --scale 1.2`.
- Edge HUD elements not in rpos.ini (top menu bar, bottom HP/STA/PSI bars,
  weapon selector) still get clipped by the matrix scale — they're
  positioned by the engine, not by rpos.ini. Mitigation requires per-
  element pivot scaling which was investigated and parked as future work.
- Must be installed alongside `neocron-rpos-bitmap-scale` for the
  compensation to make sense; without it the windows will be drawn at the
  pre-compensated positions (slightly inward of where you expect) but at
  normal size.

## [0.1.1] — 2026-05-09

Iteration after first 1.5x deploy showed header overflow on SKILLS
("ABILITIES INTELLIGENCE"), FACTION ("TWILIGHT GUARDIAN") and other
windows whose RPOSBIG-rendered titles ran outside the 2004-pixel-size
frame artwork.

- Default preset now uses `--balanced` per-section factors rather than
  uniform 1.5x.
- RPOSBIG dropped from 1.5x → 1.2x (14px → 17px instead of 21px) — the
  main fix for header overflow.
- CHAT dropped to 1.3x (14px → 18px) — fits the chat bubble width.
- Other sections stay at 1.5x for legibility.
- `tools/scale-fonts.py` extended to support `--balanced`, `--section
  NAME=FLOAT`, and uniform-scale modes (still backwards-compatible with
  v0.1.0 invocation `scale-fonts.py 1.5`).

## [0.1.0] — 2026-05-09

Initial release. Phase 2A of the RPOS UI scaling tier.

- Ships a 1.5x-scaled `font.ini` as the default — replaces the stock
  Neocron 2 file via the launcher's `files` mapping.
- Bundles `tools/scale-fonts.py` for generating other scale factors
  (1.25 / 1.75 / 2.0 / arbitrary) from the stock source.
- `ini/font.ini-source` preserved as a verbatim copy of the stock
  Neocron Evolution font.ini for reproducible regeneration.
- No fetch entries, no DLL overrides, no env vars — pure file replacement.
- Pristine snapshot of the stock font.ini handled by the launcher's
  built-in backup mechanism; uninstall restores 2004 defaults.

### Known limitations

- Only scales text. Bitmap UI elements (frames, icons, buttons) stay
  2004 pixel-size — addressed by the planned Phase 2C `.addon32` that
  hooks D3D9 sprite batches.
- Windows may have text overflowing tightly-cropped frame artwork until
  Phase 2C ships.
- RPOS window positions in `rpos.ini` are not yet rescaled — Phase 2B
  will extend this addon to handle that.
