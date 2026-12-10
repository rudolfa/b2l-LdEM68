#!/usr/bin/env python3
"""Reproduzierbarer 300-DPI-Ausschnitt von Scan-Abbildungen aus der PDF-Vorlage.

Die PDF-Vorlage ist im Adobe-Acrobat-MRC-Format gespeichert (150-DPI-Graustufen-
Hintergrund + 300-DPI-1-Bit-Vordergrund fuer Beschriftungen und Pfeile).
Durch Rendern per pdftoppm bei 300 DPI und Zuschnitt ueber normierte Koordinaten
bleiben beide Ebenen deckungsgleich und gestochen scharf erhalten.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "tools" / "figures_manifest.json"
DEFAULT_PDF = ROOT / "Lehrgang_der_Elementarmathematik_1968.pdf"


def render_page(pdf_path: Path, page: int, dpi: int, tmpdir: Path) -> Path:
    prefix = tmpdir / f"page_{page:03d}"
    cmd = [
        "pdftoppm",
        "-png",
        "-r",
        str(dpi),
        "-f",
        str(page),
        "-l",
        str(page),
        str(pdf_path),
        str(prefix),
    ]
    subprocess.run(cmd, check=True)
    candidates = sorted(tmpdir.glob(f"page_{page:03d}*.png"))
    if not candidates:
        raise FileNotFoundError(f"pdftoppm erzeugte keine Datei fuer Seite {page}")
    return candidates[0]


def trim_whitespace(img: Image.Image, pad: int = 8, threshold: int = 245) -> Image.Image:
    gray = img.convert("L")
    mask = gray.point(lambda p: 255 if p < threshold else 0)
    bbox = mask.getbbox()
    if not bbox:
        return img
    x0 = max(0, bbox[0] - pad)
    y0 = max(0, bbox[1] - pad)
    x1 = min(img.width, bbox[2] + pad)
    y1 = min(img.height, bbox[3] + pad)
    return img.crop((x0, y0, x1, y1))


def main() -> int:
    if not MANIFEST_PATH.exists():
        print(f"Manifest fehlt: {MANIFEST_PATH}", file=sys.stderr)
        return 1

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    pdf_path = ROOT / manifest.get("source_pdf", DEFAULT_PDF.name)
    default_dpi = int(manifest.get("dpi", 300))
    figures = manifest.get("figures", [])

    if not pdf_path.exists():
        print(f"PDF-Vorlage nicht gefunden: {pdf_path}", file=sys.stderr)
        return 1

    # Gruppieren nach (page, dpi), um jede Seite nur einmal zu rendern
    by_page: dict[tuple[int, int], list[dict]] = {}
    for entry in figures:
        page = int(entry["page"])
        dpi = int(entry.get("dpi", default_dpi))
        by_page.setdefault((page, dpi), []).append(entry)

    extracted = 0
    with tempfile.TemporaryDirectory(prefix="lehrgang_fig_") as tmp:
        tmpdir = Path(tmp)
        for (page, dpi), entries in sorted(by_page.items()):
            rendered = render_page(pdf_path, page, dpi, tmpdir)
            with Image.open(rendered) as page_img:
                w, h = page_img.size
                for entry in entries:
                    x0, y0, x1, y1 = entry["box"]
                    crop_box = (
                        int(round(x0 * w)),
                        int(round(y0 * h)),
                        int(round(x1 * w)),
                        int(round(y1 * h)),
                    )
                    cropped = page_img.crop(crop_box).convert("L")
                    if entry.get("autocontrast", False):
                        cropped = ImageOps.autocontrast(cropped, cutoff=1)
                    if entry.get("trim", True):
                        cropped = trim_whitespace(
                            cropped,
                            pad=int(entry.get("pad", 6)),
                            threshold=int(entry.get("trim_threshold", 242)),
                        )
                    out_path = ROOT / entry["output"]
                    out_path.parent.mkdir(parents=True, exist_ok=True)
                    cropped.save(out_path, format="PNG", dpi=(dpi, dpi), optimize=True)
                    extracted += 1
                    print(
                        f"OK  p.{page:3d} -> {entry['output']} "
                        f"({cropped.width}x{cropped.height} px @ {dpi} DPI)"
                    )

    print(f"Fertig: {extracted} Abbildungen extrahiert.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
