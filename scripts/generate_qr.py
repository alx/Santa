#!/usr/bin/env python3
"""Generate per-receiver QR codes and a printable sheet for Xmas 2026.

Reads data/friends.yaml, builds https://www.girard-davila.net/xmas-2026/f/<id>/
for each receiver, writes static/qr/<id>.png, validates every PNG by decoding
it back to the exact URL with OpenCV, and writes docs/qr-sheet.html.
"""

from __future__ import annotations

import argparse
import html
import sys
from pathlib import Path

import cv2
import qrcode
import yaml

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BASE = "https://www.girard-davila.net/xmas-2026"


def receiver_url(base_url: str, friend_id: str) -> str:
    return f"{base_url.rstrip('/')}/f/{friend_id}/"


def decode_qr(path: Path) -> str:
    img = cv2.imread(str(path))
    if img is None:
        raise RuntimeError(f"cannot read generated QR: {path}")
    detector = cv2.QRCodeDetector()
    data, _points, _straight = detector.detectAndDecode(img)
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default=DEFAULT_BASE)
    parser.add_argument("--data", default=str(ROOT / "data" / "friends.yaml"))
    parser.add_argument("--out-dir", default=str(ROOT / "static" / "qr"))
    parser.add_argument("--sheet", default=str(ROOT / "docs" / "qr-sheet.html"))
    args = parser.parse_args()

    data = yaml.safe_load(Path(args.data).read_text(encoding="utf-8"))
    friends = data["friends"]
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    cards = []
    for friend in friends:
        friend_id = str(friend["id"])
        url = receiver_url(args.base_url, friend_id)
        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=12,
            border=4,
        )
        qr.add_data(url)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        png_path = out_dir / f"{friend_id}.png"
        img.save(png_path)

        decoded = decode_qr(png_path)
        if decoded != url:
            raise RuntimeError(
                f"QR validation failed for {friend_id}: decoded {decoded!r}, expected {url!r}"
            )
        print(f"ok {friend_id}: {url}")

        cards.append(
            f"""    <article class="qr-card">
      <h2>{html.escape(str(friend['name']))}</h2>
      <img src="../static/qr/{html.escape(friend_id)}.png" alt="QR code {html.escape(str(friend['name']))}" width="220" height="220">
      <p class="code">Code : {html.escape(str(friend['openingCode']))}</p>
      <p class="hint">Scanne pour ouvrir ton cadeau</p>
    </article>"""
        )

    sheet = f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>QR codes — Noël 2026</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 18mm 12mm;
      font-family: "Segoe UI", system-ui, sans-serif;
      color: #111;
      background: #fff;
    }}
    h1 {{ margin: 0 0 2mm; font-size: 20pt; text-align: center; }}
    .subtitle {{ margin: 0 0 8mm; text-align: center; color: #555; font-size: 10pt; }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 6mm;
    }}
    .qr-card {{
      border: 1px dashed #999;
      border-radius: 3mm;
      padding: 5mm 3mm;
      text-align: center;
      break-inside: avoid;
      page-break-inside: avoid;
    }}
    .qr-card h2 {{ margin: 0 0 2mm; font-size: 15pt; }}
    .qr-card img {{ width: 100%; max-width: 48mm; height: auto; }}
    .code {{ margin: 2mm 0 0; font-size: 12pt; font-weight: 700; letter-spacing: 0.08em; }}
    .hint {{ margin: 1mm 0 0; font-size: 8.5pt; color: #555; }}
    @media print {{
      body {{ padding: 10mm; }}
      .qr-card {{ border-color: #bbb; }}
    }}
  </style>
</head>
<body>
  <h1>Noël 2026 — QR codes</h1>
  <p class="subtitle">Découper chaque carte et la remettre à son destinataire.</p>
  <section class="grid">
{chr(10).join(cards)}
  </section>
</body>
</html>
"""
    sheet_path = Path(args.sheet)
    sheet_path.parent.mkdir(parents=True, exist_ok=True)
    sheet_path.write_text(sheet, encoding="utf-8")
    print(f"wrote {sheet_path} ({len(cards)} cards)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
