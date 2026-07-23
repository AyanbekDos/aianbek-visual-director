#!/usr/bin/env python3
"""Regression tests for Visual Director schema 1.2 upper-slot grammar."""

from __future__ import annotations

import copy
import unittest

from validate_director_score import validate_score


def make_legacy_score() -> dict:
    duration = 40.0
    lock_hash = "a" * 64
    return {
        "schema_version": "1.0",
        "score_id": "public-validator-fixture",
        "created_at": "2026-07-23T00:00:00Z",
        "status": "draft",
        "project": {
            "title": "Public validator fixture",
            "take_path": "C:/project/locked-take.mp4",
            "duration_seconds": duration,
            "media_duration_seconds": duration,
            "fps": 30,
            "language": "en",
            "observation": {
                "full_take_watched": True,
                "audio_review_method": "Continuous picture-and-sound review",
                "visual_review_method": "Continuous picture-and-sound review",
                "limitations": [],
            },
        },
        "locks": [
            {
                "layer": layer,
                "path": f"C:/project/{layer}.locked",
                "sha256": lock_hash,
                "mutation_policy": "forbidden",
                "verification": "matched",
                "notes": "Synthetic public test fixture.",
                **({"packet_sha256": "b" * 64} if layer == "audio" else {}),
            }
            for layer in ("speech", "audio", "captions", "webcam_framing", "safe_composition")
        ],
        "supporting_inputs": [],
        "editorial_intent": {
            "thesis": "Upper-slot decisions should serve the complete argument.",
            "audience": "Short-form technology viewers",
            "audience_shift": "from uncertainty to inspected understanding",
            "author_voice_notes": ["Keep the presenter direct and evidence-led."],
            "success_tests": ["The proof is legible without backstage context."],
        },
        "viewer_state_arc": [
            {
                "id": "phase-01",
                "start": 0.0,
                "end": duration,
                "state_in": "curious",
                "dramatic_question": "Can the claim be inspected?",
                "state_out": "informed",
                "payoff": "The source is shown and the implication becomes clear.",
                "evidence_density": "medium",
            }
        ],
        "global_rhythm": {
            "strategy": "Establish proof, then externalize the consequence.",
            "active_carrier_seconds": duration,
            "rest_seconds": 0.0,
            "rest_ratio": 0.0,
            "motifs": ["one source, one consequence"],
            "transition_language": ["clean cut"],
            "anti_repetition_rules": ["Do not repeat the same source crop."],
        },
        "evidence_requirements": [
            {
                "id": "source-proof",
                "claim_scope": "The fixture contains one inspectable source.",
                "source_type": "official_source",
                "verification_status": "verified",
                "acquisition_status": "planned",
                "url": "https://example.com/source",
                "asset_path": None,
                "sha256": None,
                "may_show": ["The synthetic source label"],
                "must_not_imply": ["A real endorsement"],
                "privacy": "Public synthetic fixture.",
            },
            {
                "id": "licensed-broll",
                "claim_scope": "The clip externalizes a generic situation.",
                "source_type": "licensed_media",
                "verification_status": "observed",
                "acquisition_status": "planned",
                "url": "https://example.com/media",
                "asset_path": None,
                "sha256": None,
                "may_show": ["A generic licensed situation"],
                "must_not_imply": ["That the clip depicts the real event"],
                "privacy": "Public synthetic fixture.",
            },
        ],
        "decisions": [
            {
                "id": "d01-source",
                "start": 0.0,
                "end": 20.0,
                "narrative_function": "evidence",
                "carrier": "source_evidence",
                "spoken_anchor": {
                    "start": 0.0,
                    "end": 20.0,
                    "text": "Synthetic locked words",
                    "timing_source": "fixture",
                },
                "viewer_state_in": "curious",
                "viewer_state_out": "convinced",
                "creative_job": "Make the claim inspectable once.",
                "why_now": "The claim has just been established.",
                "why_this_carrier": "An authoritative source carries the proof.",
                "why_not_rest": "The claim requires visible evidence.",
                "why_a_roll_wins": None,
                "proof_question": "Can the claim be inspected?",
                "observable_outcome": "The decisive source detail is visible.",
                "choreography": [
                    {
                        "stage": "establish",
                        "start": 0.0,
                        "end": 20.0,
                        "description": "Establish and hold the decisive source detail.",
                    }
                ],
                "attention": {
                    "primary_cues": 1,
                    "support_cues": 0,
                    "plan": "Guide attention to the decisive detail.",
                },
                "onscreen_copy": [],
                "source_ids": ["source-proof"],
                "truth_status": "verified",
                "fallback": {
                    "carrier": "a_roll_rest",
                    "trigger": "Source crop is unavailable",
                    "description": "Hold the presenter while acquisition remains blocked.",
                },
                "risk_flags": [],
                "confidence": 0.9,
            },
            {
                "id": "d02-consequence",
                "start": 20.0,
                "end": 40.0,
                "narrative_function": "understanding",
                "carrier": "semantic_broll",
                "spoken_anchor": {
                    "start": 20.0,
                    "end": 40.0,
                    "text": "Synthetic locked words",
                    "timing_source": "fixture",
                },
                "viewer_state_in": "convinced",
                "viewer_state_out": "informed",
                "creative_job": "Externalize the consequence without pretending it is proof.",
                "why_now": "The proof has already been established.",
                "why_this_carrier": "The licensed situation makes the implication immediate.",
                "why_not_rest": "The implication benefits from a concrete situation.",
                "why_a_roll_wins": None,
                "proof_question": "What does the verified claim feel like in practice?",
                "observable_outcome": "The generic situation is legible as illustration.",
                "choreography": [
                    {
                        "stage": "establish",
                        "start": 20.0,
                        "end": 40.0,
                        "description": "Establish and hold the illustrative situation.",
                    }
                ],
                "attention": {
                    "primary_cues": 1,
                    "support_cues": 0,
                    "plan": "Keep the situation immediately legible.",
                },
                "onscreen_copy": [],
                "source_ids": ["licensed-broll"],
                "truth_status": "observed",
                "fallback": {
                    "carrier": "editorial_still",
                    "trigger": "Licensed clip is unavailable",
                    "description": "Use a reviewed still with the same illustrative job.",
                },
                "risk_flags": [],
                "confidence": 0.8,
            },
        ],
        "audience_surface_gate": {
            "status": "pending",
            "review_skill": "review-public-copy",
            "reviewed_decision_ids": [],
            "zero_context_test": "pending",
            "context_leak_scan": {"status": "pending", "targets": [], "findings": []},
            "audience_questions": [],
            "backstage_exclusions": [],
            "required_resolutions": ["Review the complete synthetic surface."],
        },
        "truth_gate": {
            "release_status": "not_for_release",
            "conflicts": [],
            "required_resolutions": ["Complete editorial review."],
        },
        "handoff": {
            "execution_skill": "aianback-webcam-split-montage",
            "creative_authority": "director_score",
            "visual_plan_schema": "2.0",
            "surface_style": "source_native",
            "timing_tolerance_seconds": 0.25,
            "preserve_rests": True,
            "forbid": ["Mutating locked layers."],
            "required_outputs": ["visual_plan.json v2"],
        },
    }


def upgrade_to_1_1(payload: dict) -> dict:
    data = copy.deepcopy(payload)
    duration = float(data["project"]["duration_seconds"])
    points = [duration * index / 4 for index in range(5)]
    modes = ["split_safe", "proof_expand", "a_roll_expand", "split_safe"]
    data["schema_version"] = "1.1"
    data["layout_rhythm"] = {
        "strategy": "Change canvas when the viewer's attention job changes.",
        "target_profile": "crosspost_conservative_2026_07_22",
        "presenter_visibility_policy": "persistent_source_frame",
        "states": [
            {
                "id": f"layout-{index + 1:02d}",
                "start": points[index],
                "end": points[index + 1],
                "mode": modes[index],
                "reason": "This phase has a distinct attention and comprehension job.",
            }
            for index in range(4)
        ],
        "fixed_layout_approval": None,
    }
    data["handoff"]["platform_safe_profile"] = "crosspost_conservative_2026_07_22"
    return data


def upgrade_to_1_2(payload: dict) -> dict:
    data = upgrade_to_1_1(payload)
    duration = float(data["project"]["duration_seconds"])
    data["schema_version"] = "1.2"
    data["layout_rhythm"] = {
        "strategy": "Keep the approved fixed upper-footage/lower-presenter canvas.",
        "target_profile": "crosspost_conservative_2026_07_22",
        "presenter_visibility_policy": "persistent_source_frame",
        "states": [
            {
                "id": "layout-fixed-split",
                "start": 0.0,
                "end": duration,
                "mode": "split_safe",
                "reason": "The upper slot changes content while Aianbek remains below.",
            }
        ],
        "fixed_layout_approval": {
            "status": "approved",
            "reason": "Aianbek explicitly approved the upper-footage/lower-presenter split.",
        },
    }
    data["upper_stage_grammar"] = {
        "layout_contract": "persistent_split_top_visuals_bottom_presenter",
        "paragraph_strategy": "Group locked speech by complete argument jobs, not sentence keywords.",
        "sequence_strategy": "Direct the upper slot by the paragraph's current evidence or emotional job.",
        "caption_policy": "Locked speech captions remain separate from upper-slot editorial copy.",
        "paragraphs": [
            {
                "id": "paragraph-01-complete-argument",
                "start": 0.0,
                "end": duration,
                "controlling_idea": "The test fixture covers one complete argument.",
                "viewer_question": "Does the upper track serve the argument rather than keywords?",
                "upper_slot_job": "Move from claim to proof and release without changing the fixed split.",
            }
        ],
    }
    role_by_carrier = {
        "a_roll_rest": ("micro_rest", "none"),
        "reaction_punchline": ("reaction", "punctuate"),
        "reaction_meme": ("reaction", "punctuate"),
        "semantic_broll": ("illustration", "externalize"),
        "editorial_still": ("illustration", "externalize"),
        "generated_metaphor": ("illustration", "explain"),
        "real_ui": ("evidence", "prove"),
        "physical_proof": ("evidence", "prove"),
        "source_evidence": ("evidence", "prove"),
        "mechanism": ("mechanism", "explain"),
        "fact_card": ("data", "prove"),
    }
    for decision in data["decisions"]:
        carrier = decision["carrier"]
        role, relation = role_by_carrier[carrier]
        decision["upper_slot_unit"] = {
            "role": role,
            "paragraph_idea": decision["creative_job"],
            "visual_relation": relation,
            "source_caption": (
                "Reviewed source shown in the fixture"
                if carrier in {"real_ui", "source_evidence", "fact_card"}
                else None
            ),
            "exit_condition": "Leave when the decision's observable outcome is legible.",
        }
    return data


class DirectorScoreLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.legacy = make_legacy_score()

    def test_legacy_example_remains_valid(self) -> None:
        report, _ = validate_score(copy.deepcopy(self.legacy))
        self.assertEqual(report.errors, [])

    def test_schema_1_1_adaptive_layout_is_valid(self) -> None:
        report, _ = validate_score(upgrade_to_1_1(self.legacy))
        self.assertEqual(report.errors, [])

    def test_schema_1_2_upper_slot_grammar_is_valid(self) -> None:
        report, _ = validate_score(upgrade_to_1_2(self.legacy))
        self.assertEqual(report.errors, [])

    def test_schema_1_2_requires_upper_slot_unit(self) -> None:
        data = upgrade_to_1_2(self.legacy)
        data["decisions"][0].pop("upper_slot_unit")
        report, _ = validate_score(data)
        self.assertTrue(any("upper_slot_unit must be an object" in error for error in report.errors))

    def test_schema_1_2_blocks_evidence_as_illustration(self) -> None:
        data = upgrade_to_1_2(self.legacy)
        target = next(item for item in data["decisions"] if item["carrier"] == "source_evidence")
        target["upper_slot_unit"]["role"] = "illustration"
        report, _ = validate_score(data)
        self.assertTrue(any("is incompatible with carrier" in error for error in report.errors))

    def test_schema_1_2_requires_fixed_split_contract(self) -> None:
        data = upgrade_to_1_2(self.legacy)
        data["upper_stage_grammar"]["layout_contract"] = "adaptive_pages"
        report, _ = validate_score(data)
        self.assertTrue(any("layout_contract" in error for error in report.errors))

    def test_schema_1_2_accepts_named_compatible_pipeline(self) -> None:
        data = upgrade_to_1_2(self.legacy)
        data["handoff"]["execution_skill"] = "custom-compatible-pipeline"
        report, _ = validate_score(data)
        self.assertEqual(report.errors, [])

    def test_schema_1_1_blocks_long_fixed_layout(self) -> None:
        data = upgrade_to_1_1(self.legacy)
        duration = float(data["project"]["duration_seconds"])
        data["layout_rhythm"]["states"] = [
            {
                "id": "layout-only",
                "start": 0.0,
                "end": duration,
                "mode": "split_safe",
                "reason": "One fixed split.",
            }
        ]
        report, _ = validate_score(data)
        self.assertTrue(any("one fixed layout" in error for error in report.errors))

    def test_cutout_requires_explicit_authorization(self) -> None:
        data = upgrade_to_1_1(self.legacy)
        data["layout_rhythm"]["states"][0]["mode"] = "presenter_cutout"
        report, _ = validate_score(data)
        self.assertTrue(any("adaptive_cutout_authorized" in error for error in report.errors))


if __name__ == "__main__":
    unittest.main()
