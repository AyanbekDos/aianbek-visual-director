#!/usr/bin/env python3
"""Validate Aianbek Visual Director score structure and hard editorial invariants."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any


SCHEMA_VERSION = "1.2"
SUPPORTED_SCHEMA_VERSIONS = {"1.0", "1.1", "1.2"}
REQUIRED_LOCKS = {"speech", "audio", "captions", "webcam_framing", "safe_composition"}
SCORE_STATUSES = {"draft", "editorial_review", "approved", "blocked_pending_editorial_decision"}
RELEASE_STATUSES = {
    "not_for_release",
    "blocked_pending_editorial_decision",
    "ready_for_execution",
    "approved_for_release",
}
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
REST_CARRIERS = {"a_roll_rest", "reaction_punchline"}
SOURCE_CARRIERS = {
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
NARRATIVE_FUNCTIONS = {
    "hook",
    "curiosity",
    "question",
    "evidence",
    "reframe",
    "understanding",
    "surprise",
    "instruction",
    "example",
    "verdict",
    "resolution",
    "signature",
}
TRUTH_STATUSES = {
    "verified",
    "observed",
    "verification_required",
    "conceptual",
    "locked_conflict",
    "not_needed",
}
SOURCE_TYPES = {
    "authorized_capture",
    "official_source",
    "physical_artifact",
    "conceptual_only",
    "licensed_media",
    "generated_asset",
    "none",
}
ACQUISITION_STATUSES = {"planned", "ready", "blocked", "not_applicable"}
DENSITIES = {"quiet", "light", "medium", "dense"}
CHOREOGRAPHY_STAGES = {"establish", "guide", "action", "result", "hold", "rest", "transition"}
LAYOUT_MODES = {"split_safe", "a_roll_expand", "proof_expand", "presenter_cutout", "source_frame_inset"}
PRESENTER_VISIBILITY_POLICIES = {
    "persistent_source_frame",
    "adaptive_source_frame",
    "adaptive_cutout_authorized",
}
AUDIENCE_GATE_STATUSES = {"pending", "pass", "blocked"}
CONTEXT_SCAN_STATUSES = {"pending", "pass", "blocked", "not_applicable"}
UPPER_SLOT_ROLES = {
    "illustration",
    "evidence",
    "mechanism",
    "data",
    "identity",
    "reaction",
    "continuation",
    "micro_rest",
}
VISUAL_RELATIONS = {"prove", "explain", "externalize", "contrast", "punctuate", "bridge", "none"}
UPPER_SLOT_ROLE_COMPATIBILITY = {
    "a_roll_rest": {"micro_rest"},
    "reaction_punchline": {"reaction", "continuation"},
    "reaction_meme": {"reaction", "illustration"},
    "semantic_broll": {"illustration", "reaction", "continuation"},
    "editorial_still": {"illustration", "data", "identity", "reaction", "continuation"},
    "generated_metaphor": {"illustration", "mechanism"},
    "real_ui": {"evidence", "identity", "continuation"},
    "physical_proof": {"evidence", "mechanism", "continuation"},
    "source_evidence": {"evidence", "data", "identity", "continuation"},
    "mechanism": {"mechanism", "continuation"},
    "fact_card": {"data", "identity", "continuation"},
}
SOURCE_CAPTION_CARRIERS = {"real_ui", "source_evidence", "fact_card"}
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)


def is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def require_keys(report: Report, obj: Any, keys: set[str], where: str) -> bool:
    if not isinstance(obj, dict):
        report.error(f"{where} must be an object")
        return False
    missing = sorted(keys - set(obj))
    if missing:
        report.error(f"{where} missing keys: {', '.join(missing)}")
        return False
    return True


def validate_contiguous(
    report: Report,
    items: Any,
    duration: float,
    where: str,
    *,
    tolerance: float = 0.03,
) -> list[dict[str, Any]]:
    if not isinstance(items, list) or not items:
        report.error(f"{where} must be a non-empty array")
        return []
    valid: list[dict[str, Any]] = []
    seen: set[str] = set()
    previous_end = 0.0
    for index, item in enumerate(items):
        label = f"{where}[{index}]"
        if not require_keys(report, item, {"id", "start", "end"}, label):
            continue
        item_id = item.get("id")
        if not nonempty_string(item_id):
            report.error(f"{label}.id must be a non-empty string")
        elif item_id in seen:
            report.error(f"{label}.id duplicates {item_id}")
        else:
            seen.add(item_id)
        start = item.get("start")
        end = item.get("end")
        if not is_number(start) or not is_number(end):
            report.error(f"{label} start/end must be finite numbers")
            continue
        start_f, end_f = float(start), float(end)
        if start_f < -tolerance or end_f > duration + tolerance or end_f <= start_f:
            report.error(f"{label} has invalid range {start_f:.3f}-{end_f:.3f} for duration {duration:.3f}")
        if index == 0 and abs(start_f) > tolerance:
            report.error(f"{where} must start at 0.0, got {start_f:.3f}")
        if index > 0:
            delta = start_f - previous_end
            if delta > tolerance:
                report.error(f"{where} has gap {delta:.3f}s before {item_id}")
            elif delta < -tolerance:
                report.error(f"{where} overlaps by {-delta:.3f}s at {item_id}")
        previous_end = end_f
        valid.append(item)
    if valid and abs(previous_end - duration) > tolerance:
        report.error(f"{where} must end at {duration:.3f}, got {previous_end:.3f}")
    return valid


def validate_locks(report: Report, locks: Any) -> None:
    if not isinstance(locks, list):
        report.error("locks must be an array")
        return
    layers: list[str] = []
    for index, lock in enumerate(locks):
        where = f"locks[{index}]"
        if not require_keys(
            report,
            lock,
            {"layer", "path", "sha256", "mutation_policy", "verification", "notes"},
            where,
        ):
            continue
        layer = lock.get("layer")
        if layer not in REQUIRED_LOCKS:
            report.error(f"{where}.layer is not a required locked layer: {layer!r}")
        else:
            layers.append(layer)
        if not nonempty_string(lock.get("path")):
            report.error(f"{where}.path must be non-empty")
        if not SHA256_RE.fullmatch(str(lock.get("sha256", ""))):
            report.error(f"{where}.sha256 must be lowercase 64-character hex")
        if lock.get("mutation_policy") != "forbidden":
            report.error(f"{where}.mutation_policy must be 'forbidden'")
        if lock.get("verification") != "matched":
            report.error(f"{where}.verification must be 'matched' for a validated score")
        if layer == "audio" and "packet_sha256" in lock:
            if not SHA256_RE.fullmatch(str(lock.get("packet_sha256", ""))):
                report.error(f"{where}.packet_sha256 must be lowercase 64-character hex")
    if set(layers) != REQUIRED_LOCKS:
        missing = sorted(REQUIRED_LOCKS - set(layers))
        extra_duplicates = sorted({x for x in layers if layers.count(x) > 1})
        if missing:
            report.error(f"locks missing required layers: {', '.join(missing)}")
        if extra_duplicates:
            report.error(f"locks duplicate layers: {', '.join(extra_duplicates)}")


def validate_sources(report: Report, sources: Any) -> dict[str, dict[str, Any]]:
    if not isinstance(sources, list):
        report.error("evidence_requirements must be an array")
        return {}
    registry: dict[str, dict[str, Any]] = {}
    required = {
        "id",
        "claim_scope",
        "source_type",
        "verification_status",
        "acquisition_status",
        "url",
        "asset_path",
        "sha256",
        "may_show",
        "must_not_imply",
        "privacy",
    }
    for index, source in enumerate(sources):
        where = f"evidence_requirements[{index}]"
        if not require_keys(report, source, required, where):
            continue
        source_id = source.get("id")
        if not nonempty_string(source_id):
            report.error(f"{where}.id must be non-empty")
            continue
        if source_id in registry:
            report.error(f"{where}.id duplicates {source_id}")
            continue
        registry[source_id] = source
        if source.get("source_type") not in SOURCE_TYPES:
            report.error(f"{where}.source_type invalid: {source.get('source_type')!r}")
        verification = source.get("verification_status")
        acquisition = source.get("acquisition_status")
        if verification not in TRUTH_STATUSES:
            report.error(f"{where}.verification_status invalid: {verification!r}")
        if acquisition not in ACQUISITION_STATUSES:
            report.error(f"{where}.acquisition_status invalid: {acquisition!r}")
        if not nonempty_string(source.get("claim_scope")):
            report.error(f"{where}.claim_scope must be non-empty")
        if not isinstance(source.get("may_show"), list) or not isinstance(source.get("must_not_imply"), list):
            report.error(f"{where}.may_show and must_not_imply must be arrays")
        if verification == "verified" and not (
            nonempty_string(source.get("url")) or nonempty_string(source.get("asset_path"))
        ):
            report.error(f"{where} is verified but has neither url nor asset_path")
        if acquisition == "ready":
            if not nonempty_string(source.get("asset_path")):
                report.error(f"{where} is ready but asset_path is missing")
            if not SHA256_RE.fullmatch(str(source.get("sha256", ""))):
                report.error(f"{where} is ready but sha256 is not valid")
        elif source.get("sha256") is not None and not SHA256_RE.fullmatch(str(source.get("sha256", ""))):
            report.error(f"{where}.sha256 must be null or lowercase 64-character hex")
    return registry


def validate_choreography(report: Report, decision: dict[str, Any], where: str) -> None:
    choreography = decision.get("choreography")
    if not isinstance(choreography, list) or not choreography:
        report.error(f"{where}.choreography must be a non-empty array")
        return
    decision_start = float(decision["start"])
    decision_end = float(decision["end"])
    previous_end = decision_start
    for index, cue in enumerate(choreography):
        cue_where = f"{where}.choreography[{index}]"
        if not require_keys(report, cue, {"stage", "start", "end", "description"}, cue_where):
            continue
        if cue.get("stage") not in CHOREOGRAPHY_STAGES:
            report.error(f"{cue_where}.stage invalid: {cue.get('stage')!r}")
        if not is_number(cue.get("start")) or not is_number(cue.get("end")):
            report.error(f"{cue_where} start/end must be finite numbers")
            continue
        start, end = float(cue["start"]), float(cue["end"])
        if start < decision_start - 0.03 or end > decision_end + 0.03 or end <= start:
            report.error(f"{cue_where} range must be inside its decision")
        if start < previous_end - 0.03:
            report.error(f"{cue_where} overlaps previous choreography entry")
        previous_end = end
        if not nonempty_string(cue.get("description")):
            report.error(f"{cue_where}.description must be non-empty")


def validate_decisions(
    report: Report,
    decisions: Any,
    duration: float,
    sources: dict[str, dict[str, Any]],
    layout_states: Any = None,
    schema_version: str | None = None,
) -> tuple[float, float, int]:
    items = validate_contiguous(report, decisions, duration, "decisions")
    active_seconds = 0.0
    rest_seconds = 0.0
    proof_carriers = 0
    source_use_count: dict[str, int] = {}
    required = {
        "id",
        "start",
        "end",
        "narrative_function",
        "carrier",
        "spoken_anchor",
        "viewer_state_in",
        "viewer_state_out",
        "creative_job",
        "why_now",
        "why_this_carrier",
        "why_not_rest",
        "why_a_roll_wins",
        "proof_question",
        "observable_outcome",
        "choreography",
        "attention",
        "onscreen_copy",
        "source_ids",
        "truth_status",
        "fallback",
        "risk_flags",
        "confidence",
    }
    for index, decision in enumerate(items):
        where = f"decisions[{index}]"
        if not require_keys(report, decision, required, where):
            continue
        carrier = decision.get("carrier")
        if carrier not in CARRIERS:
            report.error(f"{where}.carrier invalid: {carrier!r}")
            continue
        span = float(decision["end"]) - float(decision["start"])
        if carrier in REST_CARRIERS:
            rest_seconds += span
        else:
            active_seconds += span
            proof_carriers += int(carrier in {"real_ui", "physical_proof", "source_evidence"})
        if decision.get("narrative_function") not in NARRATIVE_FUNCTIONS:
            report.error(f"{where}.narrative_function invalid: {decision.get('narrative_function')!r}")
        if schema_version == "1.2":
            upper_slot = decision.get("upper_slot_unit")
            if require_keys(
                report,
                upper_slot,
                {
                    "role",
                    "paragraph_idea",
                    "visual_relation",
                    "source_caption",
                    "exit_condition",
                },
                f"{where}.upper_slot_unit",
            ):
                role = upper_slot.get("role")
                relation = upper_slot.get("visual_relation")
                if role not in UPPER_SLOT_ROLES:
                    report.error(f"{where}.upper_slot_unit.role invalid: {role!r}")
                elif role not in UPPER_SLOT_ROLE_COMPATIBILITY.get(str(carrier), set()):
                    report.error(
                        f"{where}.upper_slot_unit.role {role!r} is incompatible with carrier {carrier!r}"
                    )
                if relation not in VISUAL_RELATIONS:
                    report.error(f"{where}.upper_slot_unit.visual_relation invalid: {relation!r}")
                elif relation == "none" and carrier != "a_roll_rest":
                    report.error(
                        f"{where}.upper_slot_unit.visual_relation 'none' is allowed only for a_roll_rest"
                    )
                elif relation != "none" and carrier == "a_roll_rest":
                    report.error(
                        f"{where}.upper_slot_unit for a_roll_rest must use visual_relation 'none'"
                    )
                for key in ("paragraph_idea", "exit_condition"):
                    if not nonempty_string(upper_slot.get(key)):
                        report.error(f"{where}.upper_slot_unit.{key} must be non-empty")
                source_caption = upper_slot.get("source_caption")
                if source_caption is not None and not nonempty_string(source_caption):
                    report.error(
                        f"{where}.upper_slot_unit.source_caption must be null or a non-empty string"
                    )
                if carrier in SOURCE_CAPTION_CARRIERS and not nonempty_string(source_caption):
                    report.error(
                        f"{where}.upper_slot_unit.source_caption is required for carrier {carrier!r}"
                    )
        truth = decision.get("truth_status")
        if truth not in TRUTH_STATUSES:
            report.error(f"{where}.truth_status invalid: {truth!r}")
        for key in (
            "viewer_state_in",
            "viewer_state_out",
            "creative_job",
            "why_now",
            "why_this_carrier",
            "observable_outcome",
        ):
            if not nonempty_string(decision.get(key)):
                report.error(f"{where}.{key} must be non-empty")
        anchor = decision.get("spoken_anchor")
        if require_keys(report, anchor, {"start", "end", "text", "timing_source"}, f"{where}.spoken_anchor"):
            if not is_number(anchor.get("start")) or not is_number(anchor.get("end")):
                report.error(f"{where}.spoken_anchor start/end must be finite numbers")
            elif float(anchor["start"]) < float(decision["start"]) - 0.03 or float(anchor["end"]) > float(decision["end"]) + 0.03:
                report.error(f"{where}.spoken_anchor must be inside the decision")
            if not nonempty_string(anchor.get("text")) or not nonempty_string(anchor.get("timing_source")):
                report.error(f"{where}.spoken_anchor text/timing_source must be non-empty")
        attention = decision.get("attention")
        if require_keys(report, attention, {"primary_cues", "support_cues", "plan"}, f"{where}.attention"):
            primary = attention.get("primary_cues")
            support = attention.get("support_cues")
            if not isinstance(primary, int) or isinstance(primary, bool) or primary < 0 or primary > 1:
                report.error(f"{where}.attention.primary_cues must be integer 0 or 1")
            if not isinstance(support, int) or isinstance(support, bool) or support < 0:
                report.error(f"{where}.attention.support_cues must be a non-negative integer")
            if carrier in REST_CARRIERS and primary != 0:
                report.error(f"{where} rest/punchline cannot have a primary cue")
        copy = decision.get("onscreen_copy")
        if not isinstance(copy, list) or not all(isinstance(x, str) for x in copy):
            report.error(f"{where}.onscreen_copy must be an array of strings")
        else:
            for text in copy:
                if len(text.split()) > 5:
                    report.error(f"{where}.onscreen_copy exceeds five words: {text!r}")
        source_ids = decision.get("source_ids")
        if not isinstance(source_ids, list) or not all(isinstance(x, str) for x in source_ids):
            report.error(f"{where}.source_ids must be an array of strings")
            source_ids = []
        for source_id in source_ids:
            if source_id not in sources:
                report.error(f"{where}.source_ids references unknown id {source_id!r}")
            else:
                source_use_count[source_id] = source_use_count.get(source_id, 0) + 1
        if carrier in SOURCE_CARRIERS and not source_ids:
            report.error(f"{where} active carrier {carrier} requires source_ids")
        if carrier in REST_CARRIERS:
            if decision.get("why_not_rest") is not None:
                report.error(f"{where}.why_not_rest must be null for rest/punchline")
            if not nonempty_string(decision.get("why_a_roll_wins")):
                report.error(f"{where}.why_a_roll_wins is required for rest/punchline")
            if decision.get("proof_question") is not None:
                report.error(f"{where}.proof_question must be null for rest/punchline")
            if source_ids:
                report.error(f"{where} rest/punchline should not reference evidence sources")
        else:
            if not nonempty_string(decision.get("why_not_rest")):
                report.error(f"{where}.why_not_rest is required for active carriers")
            if decision.get("why_a_roll_wins") is not None:
                report.error(f"{where}.why_a_roll_wins must be null for active carriers")
            if not nonempty_string(decision.get("proof_question")):
                report.error(f"{where}.proof_question is required for active carriers")
            if truth == "not_needed":
                report.error(f"{where} active carrier cannot use truth_status 'not_needed'")
        confidence = decision.get("confidence")
        if not is_number(confidence) or not 0 <= float(confidence) <= 1:
            report.error(f"{where}.confidence must be between 0 and 1")
        fallback = decision.get("fallback")
        if require_keys(report, fallback, {"carrier", "trigger", "description"}, f"{where}.fallback"):
            if fallback.get("carrier") not in CARRIERS:
                report.error(f"{where}.fallback.carrier invalid: {fallback.get('carrier')!r}")
            if not nonempty_string(fallback.get("trigger")) or not nonempty_string(fallback.get("description")):
                report.error(f"{where}.fallback trigger/description must be non-empty")
        if not isinstance(decision.get("risk_flags"), list):
            report.error(f"{where}.risk_flags must be an array")
        validate_choreography(report, decision, where)
        expanded_a_roll = False
        if isinstance(layout_states, list):
            expanded_a_roll = any(
                isinstance(state, dict)
                and state.get("mode") == "a_roll_expand"
                and is_number(state.get("start"))
                and is_number(state.get("end"))
                and float(state["start"]) <= float(decision["start"]) + 0.03
                and float(state["end"]) >= float(decision["end"]) - 0.03
                for state in layout_states
            )
        if carrier == "a_roll_rest" and span > 1.2 + 1e-6 and not expanded_a_roll:
            report.error(
                f"{where} leaves the persistent upper stage empty for {span:.2f}s; "
                "a_roll_rest may exceed 1.20s only inside an a_roll_expand layout state"
            )
        if carrier == "reaction_meme" and not 0.5 <= span <= 2.0:
            report.warn(f"{where} reaction_meme lasts {span:.2f}s; target 0.50-2.00s")
        if carrier == "source_evidence" and span > 4.0:
            report.warn(
                f"{where} source_evidence lasts {span:.2f}s; verify the viewer is not being asked to read a dense page"
            )
        if carrier == "editorial_still" and span > 5.0:
            report.warn(f"{where} editorial_still lasts {span:.2f}s; add a meaningful crop change or new carrier")
        if carrier not in REST_CARRIERS and carrier != "reaction_meme" and span < 1.0:
            report.warn(f"{where} active carrier lasts only {span:.2f}s")
        if carrier not in REST_CARRIERS and span > 15.0:
            report.warn(f"{where} active carrier lasts {span:.2f}s; verify it remains coherent")
    for source_id, count in sorted(source_use_count.items()):
        if count > 2:
            report.warn(
                f"source {source_id!r} appears in {count} decisions; repeat only when each appearance creates a new payoff"
            )
    return active_seconds, rest_seconds, proof_carriers


def validate_audience_surface_gate(
    report: Report,
    gate: Any,
    decisions: Any,
) -> str | None:
    required = {
        "status",
        "review_skill",
        "reviewed_decision_ids",
        "zero_context_test",
        "context_leak_scan",
        "audience_questions",
        "backstage_exclusions",
        "required_resolutions",
    }
    if not require_keys(report, gate, required, "audience_surface_gate"):
        return None

    status = gate.get("status")
    if status not in AUDIENCE_GATE_STATUSES:
        report.error(f"audience_surface_gate.status invalid: {status!r}")
    if gate.get("review_skill") != "review-public-copy":
        report.error("audience_surface_gate.review_skill must be 'review-public-copy'")

    decision_ids = [
        item.get("id")
        for item in decisions
        if isinstance(item, dict) and nonempty_string(item.get("id"))
    ] if isinstance(decisions, list) else []
    reviewed_ids = gate.get("reviewed_decision_ids")
    if not isinstance(reviewed_ids, list) or not all(nonempty_string(item) for item in reviewed_ids):
        report.error("audience_surface_gate.reviewed_decision_ids must be an array of non-empty strings")
        reviewed_ids = []
    elif len(reviewed_ids) != len(set(reviewed_ids)):
        report.error("audience_surface_gate.reviewed_decision_ids contains duplicates")
    unknown = sorted(set(reviewed_ids) - set(decision_ids))
    if unknown:
        report.error(
            "audience_surface_gate.reviewed_decision_ids contains unknown ids: "
            + ", ".join(unknown)
        )

    zero_context = gate.get("zero_context_test")
    if zero_context not in AUDIENCE_GATE_STATUSES:
        report.error(f"audience_surface_gate.zero_context_test invalid: {zero_context!r}")

    scan = gate.get("context_leak_scan")
    scan_status = None
    if require_keys(report, scan, {"status", "targets", "findings"}, "audience_surface_gate.context_leak_scan"):
        scan_status = scan.get("status")
        if scan_status not in CONTEXT_SCAN_STATUSES:
            report.error(
                "audience_surface_gate.context_leak_scan.status invalid: "
                f"{scan_status!r}"
            )
        targets = scan.get("targets")
        findings = scan.get("findings")
        if not isinstance(targets, list) or not all(nonempty_string(item) for item in targets):
            report.error("audience_surface_gate.context_leak_scan.targets must be an array of non-empty strings")
            targets = []
        if not isinstance(findings, list) or not all(nonempty_string(item) for item in findings):
            report.error("audience_surface_gate.context_leak_scan.findings must be an array of non-empty strings")
            findings = []
        if scan_status == "pass" and not targets:
            report.error("a passed context-leak scan requires at least one exact target")
        if scan_status == "pass" and findings:
            report.error("a passed context-leak scan cannot contain findings")
        if scan_status == "blocked" and not findings:
            report.error("a blocked context-leak scan must name at least one finding")

    for key in ("audience_questions", "backstage_exclusions", "required_resolutions"):
        value = gate.get(key)
        if not isinstance(value, list) or not all(nonempty_string(item) for item in value):
            report.error(f"audience_surface_gate.{key} must be an array of non-empty strings")

    if status == "pass":
        if set(reviewed_ids) != set(decision_ids) or len(reviewed_ids) != len(decision_ids):
            report.error("a passed audience-surface gate must review every decision exactly once")
        if zero_context != "pass":
            report.error("a passed audience-surface gate requires zero_context_test 'pass'")
        if scan_status != "pass":
            report.error("a passed audience-surface gate requires context_leak_scan.status 'pass'")
        if not gate.get("audience_questions"):
            report.error("a passed audience-surface gate requires audience_questions")
        if not gate.get("backstage_exclusions"):
            report.error("a passed audience-surface gate requires backstage_exclusions")
        if gate.get("required_resolutions"):
            report.error("a passed audience-surface gate cannot have required_resolutions")
    elif not gate.get("required_resolutions"):
        report.error("a pending or blocked audience-surface gate must name required_resolutions")

    return status if status in AUDIENCE_GATE_STATUSES else None


def validate_score(payload: Any) -> tuple[Report, dict[str, float | int | bool]]:
    report = Report()
    stats: dict[str, float | int | bool] = {
        "decisions": 0,
        "phases": 0,
        "paragraphs": 0,
        "rest_ratio": 0.0,
        "observation_limited": False,
    }
    if not isinstance(payload, dict):
        report.error("root must be an object")
        return report, stats
    schema_version = payload.get("schema_version")
    top_keys = {
        "schema_version",
        "score_id",
        "created_at",
        "status",
        "project",
        "locks",
        "supporting_inputs",
        "editorial_intent",
        "viewer_state_arc",
        "global_rhythm",
        "evidence_requirements",
        "decisions",
        "audience_surface_gate",
        "truth_gate",
        "handoff",
    }
    if schema_version in {"1.1", "1.2"}:
        top_keys.add("layout_rhythm")
    if schema_version == "1.2":
        top_keys.add("upper_stage_grammar")
    if not require_keys(report, payload, top_keys, "root"):
        return report, stats
    if schema_version not in SUPPORTED_SCHEMA_VERSIONS:
        report.error(f"schema_version must be one of {sorted(SUPPORTED_SCHEMA_VERSIONS)}")
    if not nonempty_string(payload.get("score_id")) or not nonempty_string(payload.get("created_at")):
        report.error("score_id and created_at must be non-empty strings")
    if payload.get("status") not in SCORE_STATUSES:
        report.error(f"status invalid: {payload.get('status')!r}")

    project = payload.get("project")
    project_keys = {
        "title",
        "take_path",
        "duration_seconds",
        "media_duration_seconds",
        "fps",
        "language",
        "observation",
    }
    duration = 0.0
    if require_keys(report, project, project_keys, "project"):
        if not is_number(project.get("duration_seconds")) or float(project["duration_seconds"]) <= 0:
            report.error("project.duration_seconds must be positive")
        else:
            duration = float(project["duration_seconds"])
        if not is_number(project.get("media_duration_seconds")) or float(project["media_duration_seconds"]) <= 0:
            report.error("project.media_duration_seconds must be positive")
        if not is_number(project.get("fps")) or float(project["fps"]) <= 0:
            report.error("project.fps must be positive")
        for key in ("title", "take_path", "language"):
            if not nonempty_string(project.get(key)):
                report.error(f"project.{key} must be non-empty")
        observation = project.get("observation")
        if require_keys(
            report,
            observation,
            {"full_take_watched", "audio_review_method", "visual_review_method", "limitations"},
            "project.observation",
        ):
            full_take_watched = observation.get("full_take_watched")
            if not isinstance(full_take_watched, bool):
                report.error("project.observation.full_take_watched must be boolean")
            elif full_take_watched is False:
                stats["observation_limited"] = True
                if payload.get("status") not in {"draft", "blocked_pending_editorial_decision"}:
                    report.error(
                        "observation-limited score status must be 'draft' or "
                        "'blocked_pending_editorial_decision'"
                    )
            if not nonempty_string(observation.get("audio_review_method")):
                report.error("project.observation.audio_review_method must be non-empty")
            if not nonempty_string(observation.get("visual_review_method")):
                report.error("project.observation.visual_review_method must be non-empty")
            if not isinstance(observation.get("limitations"), list):
                report.error("project.observation.limitations must be an array")
            elif full_take_watched is False and not any(nonempty_string(item) for item in observation["limitations"]):
                report.error("observation-limited score must name at least one limitation")

    validate_locks(report, payload.get("locks"))
    if not isinstance(payload.get("supporting_inputs"), list):
        report.error("supporting_inputs must be an array")

    intent = payload.get("editorial_intent")
    if require_keys(
        report,
        intent,
        {"thesis", "audience", "audience_shift", "author_voice_notes", "success_tests"},
        "editorial_intent",
    ):
        for key in ("thesis", "audience", "audience_shift"):
            if not nonempty_string(intent.get(key)):
                report.error(f"editorial_intent.{key} must be non-empty")
        if not isinstance(intent.get("author_voice_notes"), list) or not intent.get("author_voice_notes"):
            report.error("editorial_intent.author_voice_notes must be a non-empty array")
        if not isinstance(intent.get("success_tests"), list) or not intent.get("success_tests"):
            report.error("editorial_intent.success_tests must be a non-empty array")

    phases = validate_contiguous(report, payload.get("viewer_state_arc"), duration, "viewer_state_arc") if duration else []
    stats["phases"] = len(phases)
    for index, phase in enumerate(phases):
        where = f"viewer_state_arc[{index}]"
        if not require_keys(
            report,
            phase,
            {"id", "start", "end", "state_in", "dramatic_question", "state_out", "payoff", "evidence_density"},
            where,
        ):
            continue
        for key in ("state_in", "dramatic_question", "state_out", "payoff"):
            if not nonempty_string(phase.get(key)):
                report.error(f"{where}.{key} must be non-empty")
        if phase.get("evidence_density") not in DENSITIES:
            report.error(f"{where}.evidence_density invalid: {phase.get('evidence_density')!r}")

    if schema_version == "1.2":
        grammar = payload.get("upper_stage_grammar")
        if require_keys(
            report,
            grammar,
            {
                "layout_contract",
                "paragraph_strategy",
                "sequence_strategy",
                "caption_policy",
                "paragraphs",
            },
            "upper_stage_grammar",
        ):
            if grammar.get("layout_contract") != "persistent_split_top_visuals_bottom_presenter":
                report.error(
                    "upper_stage_grammar.layout_contract must be "
                    "'persistent_split_top_visuals_bottom_presenter'"
                )
            for key in ("paragraph_strategy", "sequence_strategy", "caption_policy"):
                if not nonempty_string(grammar.get(key)):
                    report.error(f"upper_stage_grammar.{key} must be non-empty")
            caption_policy = str(grammar.get("caption_policy", "")).lower()
            if "locked" not in caption_policy or "separate" not in caption_policy:
                report.error(
                    "upper_stage_grammar.caption_policy must state that locked captions remain separate"
                )
            paragraphs = (
                validate_contiguous(
                    report,
                    grammar.get("paragraphs"),
                    duration,
                    "upper_stage_grammar.paragraphs",
                )
                if duration
                else []
            )
            stats["paragraphs"] = len(paragraphs)
            for index, paragraph in enumerate(paragraphs):
                where = f"upper_stage_grammar.paragraphs[{index}]"
                if not require_keys(
                    report,
                    paragraph,
                    {
                        "id",
                        "start",
                        "end",
                        "controlling_idea",
                        "viewer_question",
                        "upper_slot_job",
                    },
                    where,
                ):
                    continue
                for key in ("controlling_idea", "viewer_question", "upper_slot_job"):
                    if not nonempty_string(paragraph.get(key)):
                        report.error(f"{where}.{key} must be non-empty")

    sources = validate_sources(report, payload.get("evidence_requirements"))
    declared_layout = payload.get("layout_rhythm")
    declared_layout_states = declared_layout.get("states") if isinstance(declared_layout, dict) else None
    active, rest, proof_count = (
        validate_decisions(
            report,
            payload.get("decisions"),
            duration,
            sources,
            declared_layout_states,
            str(schema_version),
        )
        if duration
        else (0, 0, 0)
    )
    decisions = payload.get("decisions")
    stats["decisions"] = len(decisions) if isinstance(decisions, list) else 0
    audience_gate_status = validate_audience_surface_gate(
        report,
        payload.get("audience_surface_gate"),
        decisions,
    )
    total = active + rest
    rest_ratio = rest / total if total > 0 else 0.0
    stats["rest_ratio"] = rest_ratio
    if proof_count == 0:
        report.warn("score contains no real_ui, physical_proof, or source_evidence decision")
    if schema_version == "1.0" and total > 0 and rest_ratio > 0.12:
        report.warn(
            f"empty/rest ratio is {rest_ratio:.1%}; persistent split targets no more than 12% micro-rest"
        )
    rhythm = payload.get("global_rhythm")
    if require_keys(
        report,
        rhythm,
        {
            "strategy",
            "active_carrier_seconds",
            "rest_seconds",
            "rest_ratio",
            "motifs",
            "transition_language",
            "anti_repetition_rules",
        },
        "global_rhythm",
    ):
        if not nonempty_string(rhythm.get("strategy")):
            report.error("global_rhythm.strategy must be non-empty")
        for key, actual in (("active_carrier_seconds", active), ("rest_seconds", rest), ("rest_ratio", rest_ratio)):
            declared = rhythm.get(key)
            if not is_number(declared) or abs(float(declared) - actual) > 0.02:
                report.error(f"global_rhythm.{key} must equal computed value {actual:.3f}")
        for key in ("motifs", "transition_language", "anti_repetition_rules"):
            if not isinstance(rhythm.get(key), list) or not rhythm.get(key):
                report.error(f"global_rhythm.{key} must be a non-empty array")

    if schema_version in {"1.1", "1.2"}:
        layout = payload.get("layout_rhythm")
        if require_keys(
            report,
            layout,
            {
                "strategy",
                "target_profile",
                "presenter_visibility_policy",
                "states",
                "fixed_layout_approval",
            },
            "layout_rhythm",
        ):
            if not nonempty_string(layout.get("strategy")):
                report.error("layout_rhythm.strategy must be non-empty")
            if not nonempty_string(layout.get("target_profile")):
                report.error("layout_rhythm.target_profile must be non-empty")
            visibility_policy = layout.get("presenter_visibility_policy")
            if visibility_policy not in PRESENTER_VISIBILITY_POLICIES:
                report.error(
                    "layout_rhythm.presenter_visibility_policy must be one of "
                    f"{sorted(PRESENTER_VISIBILITY_POLICIES)}"
                )
            states = validate_contiguous(report, layout.get("states"), duration, "layout_rhythm.states")
            modes: set[str] = set()
            for index, state in enumerate(states):
                where = f"layout_rhythm.states[{index}]"
                if not require_keys(report, state, {"start", "end", "mode", "reason"}, where):
                    continue
                mode = state.get("mode")
                if mode not in LAYOUT_MODES:
                    report.error(f"{where}.mode must be one of {sorted(LAYOUT_MODES)}")
                    continue
                modes.add(str(mode))
                if not nonempty_string(state.get("reason")):
                    report.error(f"{where}.reason must name the attention or comprehension job")
                if mode == "presenter_cutout" and visibility_policy != "adaptive_cutout_authorized":
                    report.error(f"{where} requires presenter_visibility_policy 'adaptive_cutout_authorized'")
                if schema_version == "1.2" and mode != "split_safe":
                    report.error(f"{where} schema 1.2 requires mode 'split_safe'")
                span = float(state["end"]) - float(state["start"])
                if span > 30:
                    report.warn(f"{where} holds {mode!r} for {span:.2f}s; review whether the canvas has become a template")
            approval = layout.get("fixed_layout_approval")
            fixed_approved = (
                isinstance(approval, dict)
                and approval.get("status") == "approved"
                and nonempty_string(approval.get("reason"))
            )
            if schema_version == "1.1" and duration > 30 and len(modes) < 2 and not fixed_approved:
                report.error(
                    "layout_rhythm uses one fixed layout for a master longer than 30s; "
                    "add a meaningful second state or explicit fixed_layout_approval"
                )
            if schema_version == "1.2" and visibility_policy != "persistent_source_frame":
                report.error(
                    "schema 1.2 requires layout_rhythm.presenter_visibility_policy "
                    "'persistent_source_frame'"
                )

    truth_gate = payload.get("truth_gate")
    conflicts: list[Any] = []
    release_status = None
    if require_keys(report, truth_gate, {"release_status", "conflicts", "required_resolutions"}, "truth_gate"):
        release_status = truth_gate.get("release_status")
        if release_status not in RELEASE_STATUSES:
            report.error(f"truth_gate.release_status invalid: {release_status!r}")
        conflicts = truth_gate.get("conflicts")
        if not isinstance(conflicts, list):
            report.error("truth_gate.conflicts must be an array")
            conflicts = []
        for index, conflict in enumerate(conflicts):
            where = f"truth_gate.conflicts[{index}]"
            if require_keys(
                report,
                conflict,
                {"id", "locked_text", "verified_scope", "risk", "mitigation", "resolution_required"},
                where,
            ):
                for key in ("id", "locked_text", "verified_scope", "risk", "mitigation", "resolution_required"):
                    if not nonempty_string(conflict.get(key)):
                        report.error(f"{where}.{key} must be non-empty")
        required_resolutions = truth_gate.get("required_resolutions")
        if not isinstance(required_resolutions, list):
            report.error("truth_gate.required_resolutions must be an array")
        elif stats["observation_limited"] and not any(nonempty_string(item) for item in required_resolutions):
            report.error("observation-limited score must require completion of the full AV review")

    if stats["observation_limited"] and release_status not in {
        "not_for_release",
        "blocked_pending_editorial_decision",
    }:
        report.error(
            "observation-limited score requires truth_gate.release_status "
            "'not_for_release' or 'blocked_pending_editorial_decision'"
        )

    has_locked_conflict = any(
        isinstance(item, dict) and item.get("verification_status") == "locked_conflict"
        for item in (payload.get("evidence_requirements") or [])
    ) or any(
        isinstance(item, dict) and item.get("truth_status") == "locked_conflict"
        for item in (payload.get("decisions") or [])
    )
    if has_locked_conflict:
        if not conflicts:
            report.error("locked_conflict exists but truth_gate.conflicts is empty")
        if release_status != "blocked_pending_editorial_decision":
            report.error("locked_conflict requires truth_gate.release_status 'blocked_pending_editorial_decision'")
        if payload.get("status") != "blocked_pending_editorial_decision":
            report.error("locked_conflict requires score status 'blocked_pending_editorial_decision'")

    if payload.get("status") == "approved" and audience_gate_status != "pass":
        report.error("approved score requires audience_surface_gate.status 'pass'")
    if release_status in {"ready_for_execution", "approved_for_release"} and audience_gate_status != "pass":
        report.error(
            f"truth_gate.release_status {release_status!r} requires "
            "audience_surface_gate.status 'pass'"
        )

    handoff = payload.get("handoff")
    handoff_keys = {
        "execution_skill",
        "creative_authority",
        "visual_plan_schema",
        "surface_style",
        "timing_tolerance_seconds",
        "preserve_rests",
        "forbid",
        "required_outputs",
    }
    if schema_version in {"1.1", "1.2"}:
        handoff_keys.add("platform_safe_profile")
    if require_keys(report, handoff, handoff_keys, "handoff"):
        if not nonempty_string(handoff.get("execution_skill")):
            report.error("handoff.execution_skill must name the compatible execution pipeline")
        if handoff.get("creative_authority") != "director_score":
            report.error("handoff.creative_authority must be 'director_score'")
        if handoff.get("visual_plan_schema") != "2.0":
            report.error("handoff.visual_plan_schema must be '2.0'")
        if handoff.get("surface_style") not in {
            "source_native",
            "legacy_framed",
        }:
            report.error("handoff.surface_style must be 'source_native' or 'legacy_framed'")
        if schema_version in {"1.1", "1.2"} and not nonempty_string(handoff.get("platform_safe_profile")):
            report.error("handoff.platform_safe_profile must be non-empty for schema 1.1 or 1.2")
        if handoff.get("preserve_rests") is not True:
            report.error("handoff.preserve_rests must be true")
        if not is_number(handoff.get("timing_tolerance_seconds")) or not 0 <= float(handoff["timing_tolerance_seconds"]) <= 0.5:
            report.error("handoff.timing_tolerance_seconds must be between 0 and 0.5")
        for key in ("forbid", "required_outputs"):
            if not isinstance(handoff.get(key), list) or not handoff.get(key):
                report.error(f"handoff.{key} must be a non-empty array")
    return report, stats


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("score", type=Path)
    parser.add_argument("--strict", action="store_true", help="Treat warnings as validation failures")
    parser.add_argument("--json", action="store_true", dest="json_output", help="Emit machine-readable report")
    args = parser.parse_args()

    try:
        payload = json.loads(args.score.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"ERROR: score not found: {args.score}", file=sys.stderr)
        return 1
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read score: {exc}", file=sys.stderr)
        return 1

    report, stats = validate_score(payload)
    if args.json_output:
        print(json.dumps({"errors": report.errors, "warnings": report.warnings, "stats": stats}, ensure_ascii=False, indent=2))
    else:
        for message in report.errors:
            print(f"ERROR: {message}")
        for message in report.warnings:
            print(f"WARNING: {message}")
        if not report.errors and (not args.strict or not report.warnings):
            observation_note = ", observation-limited" if stats["observation_limited"] else ""
            print(
                "PASS: director score is structurally valid "
                f"({stats['decisions']} decisions, {stats['phases']} phases, "
                f"{stats['paragraphs']} semantic paragraphs, "
                f"{float(stats['rest_ratio']):.1%} rest{observation_note})"
            )
    if report.errors:
        return 1
    if args.strict and report.warnings:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
