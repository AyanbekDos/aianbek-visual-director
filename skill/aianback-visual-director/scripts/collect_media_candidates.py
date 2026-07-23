#!/usr/bin/env python3
"""Collect unselected stock or GIF candidates for a director-approved visual job.

This helper intentionally never selects, crops, wraps, renders, or publishes a
candidate. It produces a small metadata shortlist for director review.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def dump(payload: dict[str, Any], output_dir: Path | None, dry_run: bool) -> None:
    rendered = json.dumps(payload, ensure_ascii=False, indent=2)
    print(rendered)
    if not dry_run and output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / "candidate-search-result.json").write_text(rendered + "\n", encoding="utf-8")


def base_payload(args: argparse.Namespace) -> dict[str, Any]:
    return {
        "schema_version": "1.0",
        "created_at": utc_now(),
        "slot_id": args.slot_id,
        "query": args.query,
        "selection_status": "unreviewed",
        "director_selection_required": True,
        "license_verification_required": True,
        "must_not_imply": [
            "Observed product behavior",
            "Verified factual claim",
            "Director approval from search rank",
        ],
    }


def collect_stock(args: argparse.Namespace) -> dict[str, Any]:
    upstream = Path(args.upstream).resolve()
    module_path = upstream / "tools" / "video" / "direct_clip_search.py"
    if not module_path.is_file():
        raise SystemExit(f"OpenMontage direct_clip_search was not found: {module_path}")
    sys.path.insert(0, str(upstream))
    from tools.video.direct_clip_search import DirectClipSearch  # type: ignore[import-not-found]

    inputs: dict[str, Any] = {
        "output_dir": str(Path(args.output_dir).resolve()),
        "queries": [{"query": args.query, "slot_id": args.slot_id, "kind": args.kind}],
        "clips_per_query": args.clips_per_query,
        "extract_thumbnails": True,
        "timeout_seconds": args.timeout_seconds,
    }
    filters = {key: value for key, value in {
        "orientation": args.orientation,
        "min_duration": args.min_duration,
        "max_duration": args.max_duration,
        "min_width": args.min_width,
    }.items() if value is not None}
    if filters:
        inputs["filters"] = filters
    if args.source:
        inputs["sources"] = args.source
    result = DirectClipSearch().execute(inputs)
    payload = base_payload(args)
    payload.update({
        "mode": "stock",
        "tool": "openmontage.direct_clip_search",
        "tool_result": {
            "success": result.success,
            "error": result.error,
            "duration_seconds": result.duration_seconds,
            "resolved_sources": result.data.get("resolved_sources", []),
            "errors": result.data.get("errors", []),
        },
        "candidates": result.data.get("clips", []),
        "review_instruction": "Inspect thumbnails and provenance. Record licenses and choose manually in candidate-ledger.json.",
    })
    return payload


def collect_gif(args: argparse.Namespace) -> dict[str, Any]:
    api_key = os.environ.get("GIPHY_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("GIPHY_API_KEY is required for GIF metadata search. Do not print or persist it.")
    query = urllib.parse.urlencode({"api_key": api_key, "q": args.query, "limit": args.limit, "rating": "pg-13"})
    request = urllib.request.Request(
        f"https://api.giphy.com/v1/gifs/search?{query}", headers={"User-Agent": "AianbekVisualDirector/1.0"}
    )
    with urllib.request.urlopen(request, timeout=args.timeout_seconds) as response:
        data = json.loads(response.read().decode("utf-8"))
    candidates = []
    for item in data.get("data", []):
        images = item.get("images") or {}
        mp4_variant = images.get("original_mp4") or {}
        original_variant = images.get("original") or {}
        mp4_url = mp4_variant.get("mp4") or original_variant.get("mp4")
        gif_url = original_variant.get("url")
        candidate = {
            "id": item.get("id"),
            "title": item.get("title"),
            "url": item.get("url"),
            "creator_or_rightsholder": (item.get("user") or {}).get("display_name") or "verification_required",
            "source_tld": item.get("source_tld"),
            "material_kind": "gif",
            "preview_mp4_url": mp4_url,
            "preview_gif_url": gif_url,
            "width": int(mp4_variant.get("width") or original_variant.get("width") or 0),
            "height": int(mp4_variant.get("height") or original_variant.get("height") or 0),
            "license": "verification_required",
            "selection_status": "unreviewed",
        }
        if args.download_previews and mp4_url:
            clip_dir = Path(args.output_dir).resolve() / "clips"
            clip_dir.mkdir(parents=True, exist_ok=True)
            local_path = clip_dir / f"giphy_{item.get('id')}.mp4"
            request = urllib.request.Request(mp4_url, headers={"User-Agent": "AianbekVisualDirector/1.0"})
            with urllib.request.urlopen(request, timeout=args.timeout_seconds) as response:
                local_path.write_bytes(response.read())
            candidate.update({
                "preview_path": str(local_path),
                "preview_sha256": sha256(local_path),
                "preview_bytes": local_path.stat().st_size,
            })
        candidates.append(candidate)
    payload = base_payload(args)
    payload.update({
        "mode": "gif",
        "tool": "giphy_metadata_search",
        "candidates": candidates,
        "review_instruction": (
            "Preview files were downloaded but nothing was selected. Verify rights, inspect the full loop, "
            "and record the chosen in/out before production."
            if args.download_previews
            else "No GIF was downloaded or selected. Verify rights and inspect the source before any use."
        ),
    })
    return payload


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    for mode in ("stock", "gif"):
        child = sub.add_parser(mode)
        child.add_argument("--output-dir", required=True)
        child.add_argument("--slot-id", required=True)
        child.add_argument("--query", required=True)
        child.add_argument("--limit", type=int, default=3)
        child.add_argument("--timeout-seconds", type=float, default=120)
        child.add_argument("--dry-run", action="store_true")
    stock = sub.choices["stock"]
    stock.add_argument("--upstream", required=True)
    stock.add_argument("--kind", choices=("video", "image", "any"), default="video")
    stock.add_argument("--clips-per-query", type=int, default=3)
    stock.add_argument("--source", action="append")
    stock.add_argument("--orientation", choices=("landscape", "portrait", "square"))
    stock.add_argument("--min-duration", type=float)
    stock.add_argument("--max-duration", type=float)
    stock.add_argument("--min-width", type=int)
    sub.choices["gif"].add_argument("--download-previews", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.limit < 1 or args.limit > 20:
        raise SystemExit("--limit must be between 1 and 20")
    if args.mode == "stock" and not 1 <= args.clips_per_query <= 20:
        raise SystemExit("--clips-per-query must be between 1 and 20")
    if args.dry_run:
        payload = base_payload(args)
        payload.update({
            "mode": args.mode,
            "status": "dry_run",
            "review_instruction": "No search, download, selection, or write was performed.",
        })
        dump(payload, None, True)
        return
    payload = collect_stock(args) if args.mode == "stock" else collect_gif(args)
    dump(payload, Path(args.output_dir), False)


if __name__ == "__main__":
    main()
