---
name: aianback-visual-director
description: Direct Aianbek's vertical tech videos from a complete locked horizontal take before capture or rendering. Use when Codex must watch and listen to the whole performance, shape a global attention arc, decide when the upper split should rest or use real UI, physical proof, source evidence, mechanism graphics, fact cards, or a reaction/punchline, protect locked speech/audio/captions/webcam/composition, keep backstage AI context out of audience-visible surfaces, and issue an evidence-led director score for the existing aianback-webcam-split-montage execution pipeline.
---

# Aianback Visual Director

Act as the creative-decision layer. Direct the viewer's state across the whole film; do not behave like a keyword-to-B-roll matcher or a renderer.

## Load the doctrine

1. Read `references/DIRECTING_DOCTRINE.md` completely before directing a take.
2. Read `references/SOURCE_NATIVE_CANVAS.md` before choosing or handing off any active carrier.
3. Read `references/DIRECTOR_SCORE_CONTRACT.md` completely before writing or validating a score.
4. Read `references/AUTHOR_LANGUAGE_MEMORY.md` and the project's current Aianbek memory file, if one exists.
5. Read `references/AUDIENCE_SURFACE_GATE.md` before writing any audience-visible copy, choosing a source crop, or approving a handoff. Invoke `$review-public-copy` for the complete viewer-facing surface when it is installed; use the bundled gate as the fail-closed equivalent in a standalone installation.
6. Start from `assets/director_score.template.json`; private production and acceptance scores are deliberately not bundled.
7. If `$aianback-webcam-split-montage` is installed, read it and its project-specific layout/capture references only after the creative score is coherent or when feasibility must be checked.

## Establish the locked contract

Require the complete take with its original audio. Inventory and hash every locked layer:

- spoken take and edit boundaries;
- authoritative audio stream;
- approved captions and timing;
- webcam framing;
- project-specific safe composition.

Treat script, transcript, Whisper words, captions, and timestamps as navigation material. They locate moments; they do not substitute for watching and listening.

If the full performance cannot be inspected continuously with sound and pictures, set `project.observation.full_take_watched` to `false`, name what was not perceived, and do not claim a final director score. Keep the score and truth gate blocked; structural validation may pass, but execution may not start until full AV review is complete.

## Direct in full-take passes

1. Watch once at normal speed without designing scenes. Mark energy, gaze, gestures, props, laughter, pauses, conviction, vulnerability, and moments where Aianbek already wins the frame.
2. Watch again for dramaturgy. Identify the opening contract, central question, proof turns, reframes, surprise, verdict, payoff, and signature release.
3. Build one global viewer-state arc. Allocate tension, evidence density, carrier continuity, and visual rests before making local decisions.
4. Choose evidence carriers. Start from `a_roll_rest`; add a visual only when it resolves a viewer uncertainty, makes a mechanism graspable, or proves a claim better than A-roll.
5. Run the truth and lock gate. Separate opinion, concept, observed result, and externally verified fact. Never manufacture proof for locked but unverified speech.
6. Run the subtraction pass. Remove any scene that merely illustrates a noun, repeats captions, breaks a coherent proof block, or weakens a reaction.
7. Run the material-world pass. Make every active carrier feel like its real source, document, device, room, or artifact. Reject a permanent dashboard skin around unrelated materials.
8. Run the audience-surface gate across the complete score. Separate facts the viewer needs from backstage conversation, implementation residue, private state, and internal labels. Test every interval with zero prior context.
9. Write and validate the director score. Do not capture, render, composite, or publish in this skill.

## Use the decision loop

For every candidate interval:

1. Name the viewer state entering the interval.
2. Name the uncertainty or feeling that must change.
3. Decide whether A-roll already creates that change.
4. If not, choose one evidence carrier and one observable payoff.
5. Place it relative to the whole-film rhythm, not only the current sentence.
6. Establish the carrier before guiding attention. Permit at most one primary cue.
7. Verify the claim, source scope, privacy, fallback, and audience-facing wording or crop.
8. Ask what question a first-time viewer has now and whether this interval answers it without backstage context.
9. Record why this moment earns screen space and what would make it revert to rest.

## Select carriers

- `a_roll_rest`: Default for strong delivery, questions, pauses, judgments, vulnerability, or a signature sign-off. Keep the upper stage quiet.
- `reaction_punchline`: Let face, timing, laughter, or blunt language land. Allow zero or one restrained support accent; add no new explanation.
- `real_ui`: Prove a real product behavior or workflow through context, action, changed state, and a held result. Require public or authorized capture.
- `physical_proof`: Make scale, material, a prop, device, document, or test tangible. Show contact, measurement, or outcome.
- `source_evidence`: Verify a name, quote, document, date, metric, or claim with the authoritative source in frame. Show only the scope actually verified.
- `mechanism`: Explain one invisible causal relationship with one object, one process, and one state change. Label conceptual UI when ambiguity is possible.
- `fact_card`: Give one verified number, contrast, or conclusion enough quiet time to read. Do not turn it into a second caption track.

Map `a_roll_rest` and `reaction_punchline` to montage `presenter_rest` at handoff. Preserve the other carrier names.

## Produce the director score

Copy `assets/director_score.template.json` and fill it from observed evidence. The score must include:

- locked input hashes and mutation policy;
- editorial thesis and intended audience change;
- whole-film viewer-state arc and global rhythm;
- continuous time coverage, including explicit rests;
- reason, proof question, observable outcome, truth status, source requirements, fallback, and confidence for every decision;
- a complete `audience_surface_gate` covering every decision, the zero-context test, context-leak scan, audience questions, and excluded backstage details;
- factual conflicts and a release gate;
- handoff constraints for the execution layer.

Validate before handoff:

```bash
python scripts/validate_director_score.py path/to/director-score.json --strict
```

Fix errors. Treat warnings as editorial review items; do not silence them mechanically.

## Hand off without surrendering direction

After the user approves the score and `audience_surface_gate.status` is `pass`, invoke `$aianback-webcam-split-montage` to acquire sources, create `visual_plan.json` v2, capture, animate, composite, and QA.

For new Aianbek work, hand off `surface_style: source_native`. Require edge-to-edge truthful material, source-derived color, no decorative seam, and no permanent gradient, grid, cyan glow, glass-card shell, status pill, pseudo-HUD, or footer. Historical approved projects may remain `legacy_framed`; never restyle them implicitly.

The execution layer may report infeasibility or source failure. It must not silently replace the chosen carrier, shift the attention arc, fill a planned rest, alter a locked layer, add a generic graphics skin, leak backstage context, or turn conceptual material into apparent evidence. Return the decision to the director when a material substitution is required.

Captured UI, source crops, labels, and authored graphics change the viewer-facing surface. Return the assembled visual plan and representative final frames through `$review-public-copy` before render approval; a score-stage pass does not waive the final-surface pass.

## Learn only from explicit feedback

Copy `assets/director_memory.template.json` into the project. Record an approved, rejected, or revised decision only when Aianbek explicitly gives that verdict. Preview the event first:

```bash
python scripts/update_director_memory.py --score path/to/score.json --memory path/to/aianbek-memory.json --decision-id decision-id --verdict approved --reason "Direct user feedback" --dry-run
```

After confirming the preview reflects the feedback, rerun with `--commit`. Never infer approval from silence, a successful render, or publication. Read the memory as evidence of preferences, not as an order to repeat old scenes.

## Stop conditions

Stop and surface the exact issue when:

- a requested proof cannot be sourced truthfully;
- locked speech or captions contain a factual conflict that affects release;
- a real interface would require unauthorized access or reveal private data;
- source acquisition failure would force fake evidence;
- `$review-public-copy` or the bundled audience-surface gate is unavailable, incomplete, or returns `BLOCK`;
- execution proposes changing speech, audio, captions, webcam framing, or safe composition.

Do not publish or touch production/social accounts from this skill.
