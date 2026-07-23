# Director score contract

## Contents

1. Purpose
2. Top-level structure
3. Locked inputs
4. Viewer-state arc and rhythm
5. Upper-stage grammar
6. Evidence requirements
7. Decision records
8. Truth and release gate
9. Audience-surface gate
10. Execution handoff
11. Validation

## 1. Purpose

`director-score.json` is the creative source of truth between a locked performance and the execution pipeline. It records why the viewer should see something, what must become observable, where A-roll should win, how the canvas changes, and what truth or lock constraints execution must preserve.

It is not a frame-by-frame render specification. Selector rectangles, easing curves, capture commands, and compositor implementation belong in `visual_plan.json` v2 and capture manifests after the score is approved.

Use `schema_version: "1.2"` for new work. The validator continues to read historical `1.0` and `1.1` scores.

## 2. Top-level structure

Required keys:

```json
{
  "schema_version": "1.2",
  "score_id": "project-slug-v1",
  "created_at": "2026-07-20T00:00:00Z",
  "status": "editorial_review",
  "project": {},
  "locks": [],
  "supporting_inputs": [],
  "editorial_intent": {},
  "viewer_state_arc": [],
  "global_rhythm": {},
  "layout_rhythm": {},
  "upper_stage_grammar": {},
  "evidence_requirements": [],
  "decisions": [],
  "audience_surface_gate": {},
  "truth_gate": {},
  "handoff": {}
}
```

Allowed score statuses:

- `draft`
- `editorial_review`
- `approved`
- `blocked_pending_editorial_decision`

### `project`

Required fields:

- `title`
- `take_path`
- `duration_seconds`: creative timeline duration
- `media_duration_seconds`: probed container duration
- `fps`
- `language`
- `observation.full_take_watched`
- `observation.audio_review_method`
- `observation.visual_review_method`
- `observation.limitations`

Set `full_take_watched` only after a continuous full-take review with both picture and sound. If access is incomplete, set it to `false`, name every missing observation, and keep the score in `draft` or `blocked_pending_editorial_decision`. Its truth gate must remain `not_for_release` or `blocked_pending_editorial_decision` and must require completion of the full AV review. Such a score may validate structurally, but it is not a final creative approval and cannot enter execution.

## 3. Locked inputs

`locks` must include exactly one record for each required layer:

- `speech`
- `audio`
- `captions`
- `webcam_framing`
- `safe_composition`

Each record needs:

```json
{
  "layer": "captions",
  "path": "C:/absolute/path/captions.ass",
  "sha256": "64-lowercase-hex-characters",
  "mutation_policy": "forbidden",
  "verification": "matched",
  "notes": "Approved text and timing remain byte-identical."
}
```

For audio, add `packet_sha256` when available. A layer may share a file with another layer, but its semantic lock remains separate.

Put non-authoritative script, word timings, research, prior plans, and benchmark files in `supporting_inputs`. Their hashes improve traceability but do not turn them into editable sources of truth.

## 4. Viewer-state arc and rhythm

### `viewer_state_arc`

Cover the complete creative timeline with ordered, non-overlapping phases. Each phase needs:

- `id`
- `start`, `end`
- `state_in`
- `dramatic_question`
- `state_out`
- `payoff`
- `evidence_density`: `quiet`, `light`, `medium`, or `dense`

Phases are global dramatic movements, not individual scenes.

### `global_rhythm`

Required fields:

- `strategy`
- `active_carrier_seconds`
- `rest_seconds`
- `rest_ratio`
- `motifs`
- `transition_language`
- `anti_repetition_rules`

Count both `a_roll_rest` and `reaction_punchline` as rest. The validator recomputes these values from decisions.

For a persistent split, keep each `a_roll_rest` at 0.3-1.2 seconds and the total empty-rest ratio at or below about 12 percent unless the owner explicitly approves a different composition. Track semantic holds as their actual active carrier, not as rest. Repeating the same source in more than two decisions requires an explicit accumulation reason.

## 5. Upper-stage grammar

Schema `1.2` requires one top-level `upper_stage_grammar`:

```json
{
  "layout_contract": "persistent_split_top_visuals_bottom_presenter",
  "paragraph_strategy": "Group locked speech by complete argument jobs, not sentence keywords.",
  "sequence_strategy": "Let upper-slot material illustrate, prove, explain, identify, quantify, punctuate, continue, or briefly rest.",
  "caption_policy": "Locked speech captions remain separate from upper-slot editorial copy.",
  "paragraphs": [
    {
      "id": "paragraph-01-hook",
      "start": 0.0,
      "end": 12.4,
      "controlling_idea": "The opening claim creates a question worth following.",
      "viewer_question": "What happened, and why does it matter?",
      "upper_slot_job": "Prove the claim once, then hold the question."
    }
  ]
}
```

Paragraphs cover the complete creative timeline without gaps or overlaps. Each paragraph must name one controlling idea, the viewer's current question, and the upper slot's job. The `layout_contract` fixes footage and visual material above and Aianbek's locked webcam performance below. The `caption_policy` must explicitly preserve locked speech captions as a separate layer.

## 6. Evidence requirements

Create one record for each real capture, physical artifact, source, or conceptual constraint referenced by a decision.

Required fields:

```json
{
  "id": "source-id",
  "claim_scope": "The exact thing this evidence may support",
  "source_type": "official_source",
  "verification_status": "verified",
  "acquisition_status": "planned",
  "url": "https://authoritative.example/page",
  "asset_path": null,
  "sha256": null,
  "may_show": ["Verified name", "Verified role"],
  "must_not_imply": ["Unverified separate recommendation"],
  "privacy": "Public page; capture without account state."
}
```

Allowed `source_type` values:

- `authorized_capture`
- `official_source`
- `physical_artifact`
- `conceptual_only`
- `licensed_media`
- `generated_asset`
- `none`

Allowed `verification_status` values:

- `verified`
- `observed`
- `verification_required`
- `conceptual`
- `locked_conflict`
- `not_needed`

Allowed `acquisition_status` values:

- `planned`
- `ready`
- `blocked`
- `not_applicable`

`ready` requires a real `asset_path` and SHA-256. `verified` requires an authoritative URL or a ready verified asset. Keep verification separate from acquisition: a URL can be verified while its local capture remains planned.

## 7. Decision records

Decisions must cover the complete timeline without gaps or overlaps. Explicitly score silence and visual rest.

Schemas `1.1` and `1.2` require a top-level `layout_rhythm` timeline. Historical schema `1.1` permits:

- `split_safe`
- `a_roll_expand`
- `proof_expand`
- `source_frame_inset`
- `presenter_cutout`

Each state has a unique `id`, covers part of the full duration without gaps, and names the attention or comprehension reason. `presenter_cutout` requires `presenter_visibility_policy: adaptive_cutout_authorized`. For schema `1.1` films longer than 30 seconds, one fixed state requires a documented `fixed_layout_approval` reason.

Schema `1.2` uses `presenter_visibility_policy: persistent_source_frame` and `split_safe` for the complete timeline. The fixed upper-footage/lower-presenter canvas is part of the schema contract. Rhythm comes from the upper-slot decisions, not whole-frame layout changes. Schemas `1.0` and `1.1` remain readable for historical scores but are not the format for new work.

Required fields:

```json
{
  "id": "d01-hook-prop",
  "start": 0.0,
  "end": 2.07,
  "narrative_function": "hook",
  "carrier": "physical_proof",
  "spoken_anchor": {
    "start": 0.25,
    "end": 2.07,
    "text": "Exact locked words or [silence]",
    "timing_source": "clean_words.json"
  },
  "upper_slot_unit": {
    "role": "evidence",
    "paragraph_idea": "The claimed artifact is real.",
    "visual_relation": "prove",
    "source_caption": "Captured from the authorized project file",
    "exit_condition": "Leave after the decisive detail is readable."
  },
  "viewer_state_in": "scrolling indifference",
  "viewer_state_out": "curiosity",
  "creative_job": "Turn the contrarian claim into a tangible opening.",
  "why_now": "The prop arrives before explanation.",
  "why_this_carrier": "The real handwritten object is already in the take.",
  "why_not_rest": "A top macro makes the existing proof readable without inventing material.",
  "why_a_roll_wins": null,
  "proof_question": "Is the claimed artifact physically present and readable?",
  "observable_outcome": "The real artifact is readable before the reaction.",
  "choreography": [],
  "attention": {"primary_cues": 0, "support_cues": 0, "plan": "The prop is the target."},
  "onscreen_copy": [],
  "source_ids": ["hook-handwritten-prop"],
  "truth_status": "observed",
  "fallback": {"carrier": "a_roll_rest", "trigger": "Macro crop is unreadable", "description": "Keep the top quiet."},
  "risk_flags": [],
  "confidence": 0.9
}
```

Allowed carriers:

- `a_roll_rest`
- `reaction_punchline`
- `reaction_meme`
- `semantic_broll`
- `editorial_still`
- `generated_metaphor`
- `real_ui`
- `physical_proof`
- `source_evidence`
- `mechanism`
- `fact_card`

Allowed narrative functions:

- `hook`
- `curiosity`
- `question`
- `evidence`
- `reframe`
- `understanding`
- `surprise`
- `instruction`
- `example`
- `verdict`
- `resolution`
- `signature`

Allowed `truth_status` values match evidence verification states except `not_needed` may be used only for rest/punchline.

Schema `1.2` requires `upper_slot_unit` on every decision.

Allowed `role` values:

- `illustration`
- `evidence`
- `mechanism`
- `data`
- `identity`
- `reaction`
- `continuation`
- `micro_rest`

Allowed `visual_relation` values:

- `prove`
- `explain`
- `externalize`
- `contrast`
- `punctuate`
- `bridge`
- `none`

`paragraph_idea` and `exit_condition` must be non-empty. `source_caption` may be `null`, but it is required for `real_ui`, `source_evidence`, and `fact_card`.

`none` is allowed only with `a_roll_rest`. An active carrier must declare the specific work its visual performs. Upper-slot role and carrier must agree: evidence carriers cannot masquerade as illustration, semantic media cannot masquerade as proof, and a true blank micro-rest must use `micro_rest`.

### Rest fields

For `a_roll_rest` and `reaction_punchline`:

- set `why_a_roll_wins`;
- set `why_not_rest` to `null`;
- set `proof_question` to `null`;
- describe the performance outcome in `observable_outcome`;
- use zero primary cues;
- normally leave `source_ids` and `onscreen_copy` empty.

An `a_roll_rest` decision may not exceed 1.2 seconds in a persistent split. Use `reaction_punchline` only when the upper stage holds an already established low-load object; use `reaction_meme` when an actual GIF or meme appears.

### Active carrier fields

For every other carrier:

- set `why_not_rest`;
- set a concrete `proof_question` and `observable_outcome`;
- resolve every `source_id` against `evidence_requirements`;
- describe ordered choreography inside the decision interval;
- use no more than one primary attention cue;
- keep each authored callout in `onscreen_copy` to five words or fewer.

### `choreography`

Use absolute score time. Allowed stages:

- `establish`
- `guide`
- `action`
- `result`
- `hold`
- `rest`
- `transition`

Choreography may leave intentional internal quiet, but entries must be ordered, non-overlapping, and bounded by the decision.

## 8. Truth and release gate

Required structure:

```json
{
  "release_status": "blocked_pending_editorial_decision",
  "conflicts": [
    {
      "id": "conflict-id",
      "locked_text": "Exact locked wording",
      "verified_scope": "What authoritative evidence supports",
      "risk": "How viewers could be misled",
      "mitigation": "What the score does without changing locks",
      "resolution_required": "Decision required before release"
    }
  ],
  "required_resolutions": ["One concrete editorial decision"]
}
```

Allowed release states:

- `not_for_release`
- `blocked_pending_editorial_decision`
- `ready_for_execution`
- `approved_for_release`

A score containing `locked_conflict` cannot be `ready_for_execution` or `approved_for_release` until the conflict is resolved explicitly.

## 9. Audience-surface gate

Every score requires:

```json
{
  "status": "pending",
  "review_skill": "review-public-copy",
  "reviewed_decision_ids": [],
  "zero_context_test": "pending",
  "context_leak_scan": {
    "status": "pending",
    "targets": [],
    "findings": []
  },
  "audience_questions": [],
  "backstage_exclusions": [],
  "required_resolutions": ["Review the complete audience-visible surface"]
}
```

Allowed gate and zero-context states are `pending`, `pass`, and `blocked`. The scan also permits `not_applicable` only while the score remains non-executable.

Use `references/AUDIENCE_SURFACE_GATE.md` and invoke `$review-public-copy` when installed. Review locked speech and captions, authored copy, source crops, visible UI state, mechanism labels, fact cards, and cross-cut meaning as one surface.

A `pass` requires:

- every decision id in `reviewed_decision_ids` exactly once;
- `zero_context_test: pass`;
- `context_leak_scan.status: pass` with at least one exact target and no findings;
- non-empty `audience_questions` and `backstage_exclusions`;
- no `required_resolutions`.

`ready_for_execution`, `approved_for_release`, or score status `approved` requires an audience-surface pass. Acquisition introduces new crops and UI state, so the execution layer must repeat the gate before render approval.

## 10. Execution handoff

Required fields:

- `execution_skill`: `aianback-webcam-split-montage` or another named compatible pipeline
- `creative_authority`: `director_score`
- `visual_plan_schema`: `2.0`
- `surface_style`: `source_native` for new work, or `legacy_framed` only for an explicitly preserved approved project
- `platform_safe_profile`: versioned operational profile used for the final 1080x1920 union-mask QA
- `timing_tolerance_seconds`
- `preserve_rests`: `true`
- `forbid`
- `required_outputs`

Required outputs for schemas `1.1` and `1.2` include `platform-safe-layout.json`, a red-zone review proxy, and current platform-preview evidence in addition to the clean composite. Schema `1.2` also requires the assembled visual plan to preserve the fixed upper-footage/lower-presenter split and each decision's upper-slot role, visual relationship, source caption, and exit condition.

Carrier mapping:

| Director carrier | Montage `scene_mode` |
|---|---|
| `a_roll_rest` | `presenter_rest` |
| `reaction_punchline` | `presenter_rest` with at most one support accent |
| `reaction_meme` | `reaction_meme` |
| `semantic_broll` | `semantic_broll` |
| `editorial_still` | `editorial_still` |
| `generated_metaphor` | `generated_metaphor` |
| `real_ui` | `real_ui` |
| `physical_proof` | `physical_proof` |
| `source_evidence` | `source_evidence` |
| `mechanism` | `mechanism` |
| `fact_card` | `fact_card` |

Execution must preserve score intent. Any carrier substitution, filled rest, changed source scope, or timing move beyond tolerance requires director review.

For `source_native`, include generic dashboard skin in `forbid`: permanent gradients, grids or stripes, cyan glow, glass-card shells, pseudo-HUD labels, status pills, decorative footers, and a visible seam. These are not evidence carriers.

Also forbid audience leakage of prompts, chat history, internal paths or filenames, debug state, private account chrome, production notes, and unexplained agent terminology. Add an `audience_surface_qa` artifact to `required_outputs`.

## 11. Validation

Run:

```bash
python scripts/validate_director_score.py path/to/director-score.json --strict
```

The validator checks structural integrity, full timeline coverage, semantic paragraphs, upper-slot role-to-carrier compatibility, lock declarations, source resolution, attention limits, rest accounting, factual gates, and handoff invariants. It cannot judge taste. Review the whole arc, adjacent upper-slot functions, and subtraction decisions manually after validation passes.

An `observation-limited` score can pass structural validation only while its status and truth gate block execution or release. The pass message labels that condition explicitly. High A-roll/rest share is not itself a warning: there is no mandatory B-roll quota. Active carriers longer than 15 seconds still require editorial review because they often hide multiple decisions.
