
import argparse, json
from pathlib import Path
import numpy as np, cv2, os

def is_binary_mask(p):
    m = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)
    if m is None: return False
    uniq = np.unique(m)
    return set(uniq.tolist()).issubset({0,255})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    args = ap.parse_args()
    root = Path(args.root)
    report = {"packages": 0, "mask_nonbinary": [], "flow_nan": [], "empty_tiles": [], "palette_big": []}

    for pkg in root.iterdir():
        if not pkg.is_dir(): continue
        meta_p = pkg / "metadata.json"
        if not meta_p.exists(): continue
        report["packages"] += 1
        meta = json.loads(meta_p.read_text())
        # mask check
        mdir = pkg / "masks"
        for mp in sorted(mdir.glob("*.png")):
            if not is_binary_mask(mp):
                report["mask_nonbinary"].append(str(mp))
                break
        # flow check
        fdir = pkg / "flow"
        for npz in fdir.glob("*.npz"):
            d = np.load(npz)
            if np.isnan(d["u"]).any() or np.isnan(d["v"]).any():
                report["flow_nan"].append(str(npz)); break
        # palette count
        pal = meta.get("palette",{}).get("colors_rgba", [])
        if len(pal) > 256:
            report["palette_big"].append(str(pkg))

        # empty tiles (all-zero frames)
        fdir = pkg / "frames"
        for fp in sorted(fdir.glob("*.png")):
            im = cv2.imread(str(fp), cv2.IMREAD_UNCHANGED)
            if im is None: continue
            if np.max(im[...,3]) == 0:
                report["empty_tiles"].append(str(fp)); break

    outdir = root / "reports"; outdir.mkdir(exist_ok=True)
    (outdir / "audit.json").write_text(json.dumps(report, indent=2))
    print(f"[OK] Audit → {outdir/'audit.json'}")
if __name__ == "__main__":
    main()
