# v3.1 (This drop) — What’s new vs v3
- **Time-normalized optical flow**: scales Farnebäck flow by frame delay to approximate px/sec; saves `.npz` with raw flow and velocity.
- **Flow persistence**: `--flow-save npz|off` writes `flow/u_v_####.npz` (u,v,delay_ms,velocity_u,velocity_v).
- **Dual dedupe**: pHash *and* MSE gate via `--min-mse` (default 0.0). Prevents false positives on simple palettes.
- **Palette control**: `--palette-limit 256` optionally quantizes frames to <=N colors (nearest-neighbor) and records both original/reduced counts.
- **Sprite sheet gutters**: `--gutters-x`/`--gutters-y` to skip uniform pixel gutters between tiles; exact slicing, no bleed.
- **Auto margins (light)**: `--auto-margins` trims uniform outer transparent margins before grid detection/slicing.
- **Auditor tool**: `tools/validate_dataset.py` — quick sanity checks (binary masks, empty tiles, flow NaNs, palette size), emits `reports/audit.json`.
