#!/usr/bin/env python3
"""Create a contact sheet comparing original 300-DPI PNG scans with compiled TikZ vector PDFs."""
from __future__ import annotations

import argparse
import pathlib
import subprocess
import tempfile
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent


def render_pdf(pdf_path: pathlib.Path, dpi: int, tmpdir: pathlib.Path) -> Image.Image:
    prefix = tmpdir / pdf_path.stem
    subprocess.run(
        ["pdftoppm", "-png", "-r", str(dpi), "-singlefile", str(pdf_path), str(prefix)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return Image.open(prefix.with_suffix(".png")).convert("RGB")


def fit_box(img: Image.Image, max_w: int, max_h: int) -> Image.Image:
    w, h = img.size
    scale = min(max_w / max(w, 1), max_h / max(h, 1))
    return img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.Resampling.LANCZOS)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="+", help="Figure IDs, e.g. bild025 bild026")
    ap.add_argument("--out", required=True, help="Output contact sheet PNG path")
    ap.add_argument("--dpi", type=int, default=180)
    args = ap.parse_args()

    cell_w, cell_h, hdr = 360, 260, 26
    cols = 2  # left: scan, right: tikz vec
    rows = len(args.ids)
    canvas = Image.new("RGB", (cols * cell_w + 30, rows * (cell_h + hdr) + 20), (245, 245, 245))
    draw = ImageDraw.Draw(canvas)

    with tempfile.TemporaryDirectory(prefix="tikz_cmp_") as td:
        tdir = pathlib.Path(td)
        for r, fid in enumerate(args.ids):
            y0 = 10 + r * (cell_h + hdr)
            scan_p = ROOT / "figures" / "scans" / f"{fid}.png"
            vec_p = ROOT / "figures" / "vec" / f"{fid}.pdf"
            draw.text((15, y0 + 4), f"{fid}  [ORIGINAL SCAN]", fill=(40, 40, 40))
            draw.text((cell_w + 20, y0 + 4), f"{fid}  [TIKZ VEKTOR]", fill=(15, 90, 45))

            for c, path in enumerate([scan_p, vec_p]):
                x0 = 10 + c * (cell_w + 10)
                draw.rectangle([x0, y0 + hdr, x0 + cell_w - 2, y0 + hdr + cell_h - 2], fill=(255, 255, 255), outline=(200, 200, 200))
                if not path.exists():
                    draw.text((x0 + 12, y0 + hdr + 12), f"MISSING: {path.name}", fill=(180, 0, 0))
                    continue
                img = Image.open(path).convert("RGB") if path.suffix == ".png" else render_pdf(path, args.dpi, tdir)
                thumb = fit_box(img, cell_w - 16, cell_h - 16)
                px = x0 + (cell_w - thumb.width) // 2
                py = y0 + hdr + (cell_h - thumb.height) // 2
                canvas.paste(thumb, (px, py))

    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)
    print(f"OK  {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
