#!/usr/bin/env python3
"""Validate Santa Xmas 2026 gift data.

Checks both gifts linked to receivers in data/friends.yaml and pending gifts
in data/pending-gifts.yaml. Fails on missing fields, invalid URLs, missing
poster/wrap files, bad slugs, duplicate slugs, or malformed receiver data.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

import yaml

ROOT = Path(__file__).resolve().parent.parent
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
WRAP_RE = re.compile(r"^wrap-(?:[0-9]|1[0-5])\.png$")
REQUIRED = ("slug", "name", "trailer", "poster", "wrap")


def is_http_url(value: object) -> bool:
    if not isinstance(value, str):
        return False
    parsed = urlparse(value)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def check_gift(gift: object, where: str, errors: list[str]) -> str | None:
    if not isinstance(gift, dict):
        errors.append(f"{where}: gift must be a mapping")
        return None

    slug = gift.get("slug")
    label = f"{where}[{slug}]" if slug else where

    for field in REQUIRED:
        if not gift.get(field):
            errors.append(f"{label}: missing required field '{field}'")

    if slug is not None:
        if not isinstance(slug, str) or not SLUG_RE.match(slug):
            errors.append(f"{label}: slug must be lowercase letters/digits/hyphens")

    for field in ("trailer", "link"):
        value = gift.get(field)
        if value is not None and not is_http_url(value):
            errors.append(f"{label}: '{field}' must be an http(s) URL")

    poster = gift.get("poster")
    if poster:
        if not isinstance(poster, str) or "/" in poster or "\\" in poster:
            errors.append(f"{label}: poster must be a filename in static/images/posters/")
        else:
            poster_path = ROOT / "static" / "images" / "posters" / poster
            if not poster_path.is_file():
                errors.append(f"{label}: missing poster file {poster_path}")
            elif poster_path.stat().st_size < 1000:
                errors.append(f"{label}: poster file looks empty: {poster_path}")

    wrap = gift.get("wrap")
    if wrap:
        if not isinstance(wrap, str) or not WRAP_RE.match(wrap):
            errors.append(f"{label}: wrap must match wrap-0.png … wrap-15.png")
        elif not (ROOT / "static" / "images" / wrap).is_file():
            errors.append(f"{label}: missing wrap file static/images/{wrap}")

    if "isOpened" in gift and not isinstance(gift["isOpened"], bool):
        errors.append(f"{label}: isOpened must be true or false")

    if "description" in gift and not isinstance(gift["description"], str):
        errors.append(f"{label}: description must be a string")

    return slug if isinstance(slug, str) else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--friends", default=str(ROOT / "data" / "friends.yaml"))
    parser.add_argument("--pending", default=str(ROOT / "data" / "pending-gifts.yaml"))
    args = parser.parse_args()

    errors: list[str] = []
    slugs: dict[str, str] = {}
    linked = 0
    pending = 0

    friends_doc = yaml.safe_load(Path(args.friends).read_text(encoding="utf-8")) or {}
    friends = friends_doc.get("friends") or []
    if not isinstance(friends, list) or not friends:
        errors.append("friends.yaml: 'friends' must be a non-empty list")

    seen_receivers: set[str] = set()
    for idx, friend in enumerate(friends):
        if not isinstance(friend, dict):
            errors.append(f"friends[{idx}]: must be a mapping")
            continue
        fid = friend.get("id")
        if not fid:
            errors.append(f"friends[{idx}]: missing id")
            continue
        if fid in seen_receivers:
            errors.append(f"friends[{idx}]: duplicate receiver id '{fid}'")
        seen_receivers.add(str(fid))
        gifts = friend.get("gifts") or []
        if not isinstance(gifts, list):
            errors.append(f"friends[{fid}]: gifts must be a list")
            continue
        for gidx, gift in enumerate(gifts):
            slug = check_gift(gift, f"friends[{fid}].gifts[{gidx}]", errors)
            if slug:
                if slug in slugs:
                    errors.append(f"duplicate gift slug '{slug}' in {slugs[slug]} and friends[{fid}]")
                else:
                    slugs[slug] = f"friends[{fid}]"
            linked += 1

    pending_path = Path(args.pending)
    if pending_path.is_file():
        pending_doc = yaml.safe_load(pending_path.read_text(encoding="utf-8")) or {}
        pending_gifts = pending_doc.get("pending_gifts") or []
        if not isinstance(pending_gifts, list):
            errors.append("pending-gifts.yaml: pending_gifts must be a list")
        else:
            for gidx, gift in enumerate(pending_gifts):
                slug = check_gift(gift, f"pending_gifts[{gidx}]", errors)
                if slug:
                    if slug in slugs:
                        errors.append(f"duplicate gift slug '{slug}' in {slugs[slug]} and pending_gifts")
                    else:
                        slugs[slug] = "pending_gifts"
                pending += 1

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        print(f"FAILED: {len(errors)} error(s)", file=sys.stderr)
        return 1

    if pending:
        print(f"WARN: {pending} pending gift(s) not yet linked to a receiver")
    print(f"OK: {linked} linked gift(s), {pending} pending gift(s), {len(seen_receivers)} receiver(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
