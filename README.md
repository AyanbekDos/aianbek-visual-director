# Aianbek Visual Director

A creative-decision layer for vertical tech videos.

Aianbek Visual Director watches and listens to a complete locked horizontal take before anyone captures B-roll or renders a frame. It builds one global attention arc, decides when evidence is needed, protects moments where the presenter is stronger alone, and hands an explicit director score to the execution layer.

It is not a renderer, transcript-to-B-roll matcher, caption generator, or publishing tool.

## Why it exists

Technically polished editing can still feel unmistakably AI-made when every source is wrapped in the same dark dashboard, cyan glow, rounded card, status pill, and decorative motion.

This skill separates creative judgment from execution:

1. Watch the whole performance with picture and sound.
2. Read the argument and the presenter's energy as one film.
3. Shape curiosity, question, evidence, understanding, surprise, verdict, and release globally.
4. Start every interval from visual rest.
5. Add one evidence carrier only when it changes understanding or trust.
6. Preserve real UI, documents, physical proof, and sources in their native visual world.
7. Remove backstage AI context from every viewer-facing word, crop, UI state, and juxtaposition.
8. Validate the resulting `director-score.json` before capture or rendering.

## What it decides

- `a_roll_rest`
- `reaction_punchline`
- `real_ui`
- `physical_proof`
- `source_evidence`
- `mechanism`
- `fact_card`

Every active decision names the viewer-state change, proof question, observable outcome, source scope, fallback, and reason it earns screen space.

## Locked contract

The following layers remain immutable after approval:

- speech and clean edit boundaries;
- authoritative microphone audio;
- approved captions and timing;
- webcam framing;
- project-specific safe composition.

Transcript, Whisper words, and timestamps are navigation material. They never replace watching and listening to the take.

## Source-native canvas

New work defaults to `surface_style: source_native`.

The canvas should disappear behind the evidence. A website remains a website, a document remains a document, and a physical test keeps its real texture and light. Permanent grids, stripes, cyan glow, glass-card shells, pseudo-HUD labels, decorative footers, and visible seams are forbidden.

See [`SOURCE_NATIVE_CANVAS.md`](skill/aianback-visual-director/references/SOURCE_NATIVE_CANVAS.md).

## Install

The Visual Director includes a fail-closed audience-surface gate. Copy the skill folder into your Codex skills directory:

```text
~/.codex/skills/aianback-visual-director
```

If `$review-public-copy` is installed, Visual Director invokes it for the full viewer-facing review. Standalone installations use the bundled `AUDIENCE_SURFACE_GATE.md` contract and remain blocked until the same zero-context and context-leak checks pass.

Then ask Codex to use `$aianback-visual-director` on a complete take.

## Use

1. Copy `assets/director_score.template.json` into the video project.
2. Provide the complete take and identify the locked audio, captions, webcam crop, and safe composition.
3. Let the skill perform its full-take passes and write the score.
4. Run the audience-surface gate over every decision. A first-time viewer must understand each visible element without access to prompts, chat history, local paths, account state, or production notes.
5. Validate it:

```bash
python scripts/validate_director_score.py path/to/director-score.json --strict
```

6. Approve the score before any execution layer acquires sources or renders visuals.

After real sources and UI states are captured, run the audience-surface gate again on the actual crops, labels, captions, and representative composite frames. A score-stage pass does not automatically approve newly acquired material.

The optional `aianback-webcam-split-montage` skill can execute the score. Another capture/render pipeline can do the same if it preserves the score's carrier, timing, truth, rest, and locked-layer constraints.

## Author-language memory

The included memory workflow stores only explicit approved, rejected, or revised decisions. It does not learn from silence, a successful render, publication, or raw popularity metrics.

Preview a feedback event before committing it:

```bash
python scripts/update_director_memory.py \
  --score path/to/director-score.json \
  --memory path/to/director-memory.json \
  --decision-id decision-id \
  --verdict revised \
  --reason "Direct author feedback" \
  --dry-run
```

## Privacy and truth

This public repository intentionally excludes production takes, private paths, source hashes, account data, and the real acceptance score. Never fabricate a named interface, source, test, result, metric, or logo. Never publish from this skill.

## License

MIT. See [`LICENSE`](LICENSE).
