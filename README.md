# neocron-rpos-scale

Scales Neocron 2's RPOS / HUD font sizes for legibility on 1080p+ displays.

## What this does (Phase 2A)

Replaces `~/Neocron2/ini/font.ini` with a scaled version. Default ships
the **`--balanced` preset** — per-section scale factors chosen so the
larger text still fits inside the unscaled 2004-pixel-size UI frame
artwork. Headers (RPOSBIG) get 1.2x while data text (RPOS) gets 1.5x —
this is the highest legibility we can achieve without Phase 2C scaling
the bitmap frames themselves. Verified on 1920×1080 against in-game
windows on 2026-05-09 (uniform 1.5x caused header overflow on SKILLS
"ABILITIES INTELLIGENCE", FACTION "TWILIGHT GUARDIAN", etc.).

| Section   | Stock | Balanced (default) | Uniform 1.5x | Uniform 2.0x |
|-----------|-------|--------------------|--------------|--------------|
| TERMINAL  | 10    | 15 (1.5x)          | 15           | 20           |
| MAINMENU  | 9     | 14 (1.5x)          | 14           | 18           |
| CHAT      | 14    | 18 (1.3x)          | 21           | 28           |
| RPOS      | 10    | 15 (1.5x)          | 15           | 20           |
| RPOSBIG   | 14    | **17 (1.2x)**      | 21           | 28           |
| RPOSCHAT  | 11    | 15 (1.4x)          | 16           | 22           |
| DAMAGE    | 20    | 30 (1.5x)          | 30           | 40           |

This is **Phase 2A of three** — see "Limitations" below.

## Install

Via the Neocron Launcher addon manager. Pristine `font.ini` is backed up
automatically; uninstall restores the original 2004 file.

## Custom scale

The bundled `tools/scale-fonts.py` supports three modes:

```bash
# Balanced preset (the default; per-section factors that fit the frames)
python3 tools/scale-fonts.py --balanced > ini/font.ini

# Uniform scale across every section
python3 tools/scale-fonts.py 1.75 > ini/font.ini

# Per-section overrides
python3 tools/scale-fonts.py 1.5 \
    --section RPOSBIG=1.2 --section CHAT=1.3 > ini/font.ini

# After regenerating, redeploy:
cp ini/font.ini ~/Neocron2/ini/font.ini    # quick test
# OR: reinstall the addon via the launcher (uses the regenerated file)
```

The script reads `ini/font.ini-source` (the verbatim stock file from a
fresh Neocron Evolution install) and rewrites every `SIZE=` line.

## Limitations

This addon **only scales text fonts**. The RPOS scaling work has three
phases; this is the first.

| Phase | What it scales                              | Addon                       | Status        |
|-------|---------------------------------------------|-----------------------------|---------------|
| 2A    | Text (font.ini SIZE values)                 | `neocron-rpos-scale`        | this addon    |
| 2B    | Window X/Y positions (rpos.ini)             | `neocron-rpos-scale` v0.2+  | planned       |
| 2C    | Bitmap UI (frames, icons, buttons)          | `neocron-rpos-bitmap-scale` | planned (.addon32 hooking D3DXSprite) |

After installing only Phase 2A, expect:

- ✅ All in-game text (chat, RPOS labels, terminal output, damage
  numbers) visibly larger.
- ⚠ Inventory frames, button artwork, and other texture-driven UI
  elements remain the same 2004 pixel size — they will be addressed in
  Phase 2C via D3D9 sprite-batch scaling.
- ⚠ RPOS windows may now have text overflowing their frames if the
  source artwork was tightly cropped — this resolves once Phase 2C ships.

## Conflicts

None — orthogonal to graphics addons (`neocron-renodx`,
`neocron-graphics-pack`, `nc2-hd-textures`). Can be installed alongside
any of them.

## Source font reference

`ini/font.ini-source` is a verbatim copy of the stock font.ini from a
fresh Neocron Evolution install (2026-05-09). If a future client patch
changes the stock font.ini, refresh this file before regenerating.

## License

MIT — see LICENSE.
