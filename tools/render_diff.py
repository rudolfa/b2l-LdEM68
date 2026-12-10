#!/usr/bin/env python3
"""Erzeugt Side-by-Side-Vergleichsbilder (Original-PDF links vs. LaTeX-PDF rechts)."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ORIG = ROOT / "Lehrgang_der_Elementarmathematik_1968.pdf"
DEFAULT_GEN = ROOT / "build" / "lehrgang_pilot.pdf"
DEFAULT_OUT = ROOT / "build" / "diff"

# Standard-Paare (Original-Seite, generierte Seite) - werden per CLI ueberschreibbar
DEFAULT_PAIRS = [
    (3, 3),
    (13, 13),
    (21, 21),
    (32, 32),
    (37, 37),
    (50, 50),
]


def render_single(pdf: Path, page: int, dpi: int, out_prefix: Path) -> Image.Image:
    subprocess.run(
        [
            "pdftoppm",
            "-png",
            "-r",
            str(dpi),
            "-f",
            str(page),
            "-l",
            str(page),
            str(pdf),
            str(out_prefix),
        ],
        check=True,
    )
    matches = sorted(out_prefix.parent.glob(f"{out_prefix.name}*.png"))
    if not matches:
        raise FileNotFoundError(f"Keine Render-Ausgabe fuer {pdf.name} Seite {page}")
    return Image.open(matches[0]).convert("RGB")


def parse_pairs(raw: list[str]) -> list[tuple[int, int]]:
    pairs = []
    for item in raw:
        if ":" in item:
            a, b = item.split(":", 1)
            pairs.append((int(a), int(b)))
        else:
            p = int(item)
            pairs.append((p, p))
    return pairs


def main() -> int:
    parser = argparse.ArgumentParser(description="Visueller Side-by-Side-Seitenvergleich")
    parser.add_argument("--orig", type=Path, default=DEFAULT_ORIG)
    parser.add_argument("--gen", type=Path, default=DEFAULT_GEN)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--dpi", type=int, default=140)
    parser.add_argument(
        "--pages",
        nargs="*",
        help="Seitenpaare als ORIG:GEN oder P (Standard: 3, 13, 21, 32, 37, 50)",
    )
    args = parser.parse_args()

    pairs = parse_pairs(args.pages) if args.pages else DEFAULT_PAIRS
    args.out.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="lehrgang_diff_") as tmp:
        tmpdir = Path(tmp)
        for orig_p, gen_p in pairs:
            img_orig = render_single(args.orig, orig_p, args.dpi, tmpdir / f"orig_{orig_p}")
            img_gen = render_single(args.gen, gen_p, args.dpi, tmpdir / f"gen_{gen_p}")

            h = max(img_orig.height, img_gen.height)
            gap = 24
            banner = 36
            canvas = Image.new("RGB", (img_orig.width + img_gen.width + gap, h + banner), (245, 245, 245))
            canvas.paste(img_orig, (0, banner))
            canvas.paste(img_gen, (img_orig.width + gap, banner))

            draw = ImageDraw.Draw(canvas)
            draw.text((12, 10), f"ORIGINAL 1968 - Seite {orig_p}", fill=(20, 20, 20))
            draw.text((img_orig.width + gap + 12, 10), f"LATEX-SATZ - PDF-Seite {gen_p}", fill=(20, 20, 20))
            draw.line(
                [(img_orig.width + gap // 2, 0), (img_orig.width + gap // 2, h + banner)],
                fill=(180, 180, 180),
                width=2,
            )

            out_file = args.out / f"compare_orig{orig_p:03d}_gen{gen_p:03d}.png"
            canvas.save(out_file, optimize=True)
            print(f"OK  {out_file.relative_to(ROOT)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
