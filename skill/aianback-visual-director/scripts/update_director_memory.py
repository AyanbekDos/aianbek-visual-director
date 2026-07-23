#!/usr/bin/env python3
"""Record explicit Aianbek feedback on one director-score decision."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


VERDICTS = {"approved", "rejected", "revised"}
CARRIERS = {
    "a_roll_rest",
    "reaction_punchline",
    "reaction_meme",
    "semantic_broll",
    "editorial_still",
    "generated_metaphor",
    "real_ui",
    "physical_proof",
    "source_evidence",
    "mechanism",
    "fact_card",
}


def load_json(path: Path, label: str) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"ERROR: {label} not found: {path}")
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"ERROR: cannot read {label}: {exc}")
    if not isinstance(payload, dict):
        raise SystemExit(f"ERROR: {label} root must be an object")
    return payload


def find_decision(score: dict[str, Any], decision_id: str) -> dict[str, Any]:
    decisions = score.get("decisions")
    if not isinstance(decisions, list):
        raise SystemExit("ERROR: score.decisions must be an array")
    matches = [item for item in decisions if isinstance(item, dict) and item.get("id") == decision_id]
    if len(matches) != 1:
        raise SystemExit(f"ERROR: expected one decision {decision_id!r}, found {len(matches)}")
    return matches[0]


def parse_tags(raw: str) -> list[str]:
    tags = sorted({item.strip().lower() for item in raw.split(",") if item.strip()})
    if not tags:
        raise SystemExit("ERROR: --tags must contain at least one tag")
    return tags


def event_fingerprint(core: dict[str, Any]) -> str:
    encoded = json.dumps(core, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def increment_signal(memory: dict[str, Any], dimension: str, key: str, verdict: str) -> None:
    signals = memory.setdefault("signals", {})
    bucket = signals.setdefault(dimension, {}).setdefault(
        key,
        {"approved": 0, "rejected": 0, "revised": 0},
    )
    for allowed in VERDICTS:
        bucket.setdefault(allowed, 0)
    bucket[verdict] += 1


def atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(temp_name, path)
    except Exception:
        try:
            os.unlink(temp_name)
        except OSError:
            pass
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", type=Path, required=True)
    parser.add_argument("--memory", type=Path, required=True)
    parser.add_argument("--decision-id", required=True)
    parser.add_argument("--verdict", choices=sorted(VERDICTS), required=True)
    parser.add_argument("--reason", required=True, help="Faithful paraphrase of explicit user feedback")
    parser.add_argument("--tags", required=True, help="Comma-separated context tags")
    parser.add_argument("--replacement-carrier", choices=sorted(CARRIERS))
    parser.add_argument("--preference", help="Optional explicit durable preference stated by Aianbek")
    parser.add_argument("--condition", help="Condition under which --preference applies")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--commit", action="store_true")
    args = parser.parse_args()

    if not args.reason.strip():
        raise SystemExit("ERROR: --reason must be non-empty")
    if args.preference and not args.condition:
        raise SystemExit("ERROR: --condition is required with --preference")
    if args.condition and not args.preference:
        raise SystemExit("ERROR: --preference is required with --condition")

    score = load_json(args.score, "score")
    memory = load_json(args.memory, "memory")
    if score.get("schema_version") != "1.0":
        raise SystemExit("ERROR: score schema_version must be '1.0'")
    if memory.get("schema_version") != "1.0":
        raise SystemExit("ERROR: memory schema_version must be '1.0'")
    if memory.get("author") != "Aianbek":
        raise SystemExit("ERROR: memory.author must be 'Aianbek'")

    decision = find_decision(score, args.decision_id)
    tags = parse_tags(args.tags)
    snapshot = {
        "id": decision.get("id"),
        "start": decision.get("start"),
        "end": decision.get("end"),
        "carrier": decision.get("carrier"),
        "narrative_function": decision.get("narrative_function"),
        "creative_job": decision.get("creative_job"),
        "why_this_carrier": decision.get("why_this_carrier"),
    }
    core = {
        "score_id": score.get("score_id"),
        "decision_id": args.decision_id,
        "verdict": args.verdict,
        "reason": args.reason.strip(),
        "tags": tags,
        "replacement_carrier": args.replacement_carrier,
        "preference": args.preference.strip() if args.preference else None,
        "condition": args.condition.strip() if args.condition else None,
        "feedback_source": "explicit_user",
        "decision_snapshot": snapshot,
    }
    fingerprint = event_fingerprint(core)
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    event = {
        "event_id": f"feedback-{fingerprint[:16]}",
        "recorded_at": now,
        "fingerprint": fingerprint,
        **core,
    }

    updated = deepcopy(memory)
    events = updated.setdefault("events", [])
    if not isinstance(events, list):
        raise SystemExit("ERROR: memory.events must be an array")
    if any(isinstance(item, dict) and item.get("fingerprint") == fingerprint for item in events):
        raise SystemExit("ERROR: this explicit feedback event is already recorded")
    events.append(event)
    carrier = str(decision.get("carrier"))
    narrative = str(decision.get("narrative_function"))
    increment_signal(updated, "carrier", carrier, args.verdict)
    increment_signal(updated, "narrative_function", narrative, args.verdict)

    preference_record = None
    if args.preference:
        preference_record = {
            "text": args.preference.strip(),
            "condition": args.condition.strip(),
            "source_event_id": event["event_id"],
            "status": "explicit",
        }
        preferences = updated.setdefault("learned_preferences", [])
        if not isinstance(preferences, list):
            raise SystemExit("ERROR: memory.learned_preferences must be an array")
        preferences.append(preference_record)

    updated["updated_at"] = now
    if updated.get("created_at") is None:
        updated["created_at"] = now
    updated["profile_status"] = "learning"

    preview = {
        "mode": "commit" if args.commit else "dry_run",
        "memory_path": str(args.memory.resolve()),
        "event": event,
        "preference_added": preference_record,
        "signals_after": updated.get("signals"),
    }
    print(json.dumps(preview, ensure_ascii=False, indent=2))
    if args.commit:
        atomic_write_json(args.memory, updated)
        print(f"COMMITTED: {event['event_id']}")
    else:
        print("DRY RUN: memory was not changed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
