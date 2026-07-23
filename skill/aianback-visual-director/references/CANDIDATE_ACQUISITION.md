# Candidate acquisition for Visual Director

Use this reference after the director has chosen a carrier and before the execution layer captures or composites it. Acquisition finds material; it never decides the edit.

## Material hierarchy

1. Use direct public or authorized capture for `real_ui` and `source_evidence` when a claim needs proof.
2. Use a real object, test, device, room, or document for `physical_proof`.
3. Use `semantic_broll` or `editorial_still` when a concrete human situation, physical analogy, emotion, or dramatic question must become instantly legible.
4. Use `reaction_meme` when a 0.5-2.0 second social reaction sharpens irony, disbelief, or a punchline.
5. Use a deliberately authored `mechanism` or `fact_card` only for a verified or explicitly conceptual relationship.
6. Use `generated_metaphor` only as a declared conceptual visual. Never make it look like documentary evidence or a real interface.
7. Use `a_roll_rest` only as a 0.3-1.2 second micro-rest in a persistent split. For a longer low-load interval, hold a meaningful object or choose slow semantic material instead of an empty field.

If none of these improves the viewer's understanding, redesign the beat or use a micro-rest. Do not convert uncertainty into a long blank upper stage.

## Candidate ledger

Create a project-local `candidate-ledger.json` for every acquired candidate. Keep it internal until the final audience-surface review.

```json
{
  "slot_id": "d04-mechanism-context",
  "decision_id": "d04-mechanism",
  "carrier": "mechanism",
  "visual_job": "Give the viewer a two-second sense of overload before the explanation.",
  "query_intent": "One concrete visual situation, not words from the transcript.",
  "identification_test": "A first-time viewer recognizes overload within 0.5 seconds.",
  "candidate_id": "stock-001",
  "material_kind": "stock_video",
  "source_provider": "archive_org",
  "source_url": "https://example.invalid/item",
  "download_url": "https://example.invalid/media.mp4",
  "creator_or_rightsholder": "Unknown until verified",
  "license": "verification_required",
  "license_url": null,
  "acquisition_status": "candidate_only",
  "selection_status": "unreviewed",
  "may_support": ["Conceptual context"],
  "must_not_imply": ["Observed product behavior", "Verified causal claim"],
  "privacy_review": "No private account state or bystander-sensitive content.",
  "crop_review": "pending",
  "director_decision": null
}
```

Before a candidate can become selected, complete all of the following:

- the decision id and visual job still match the global attention arc;
- its source URL, creator or rightsholder when supplied, license or permission scope, and downloaded-file hash are recorded;
- the license permits the intended distribution channel, territory, duration, modification, and attribution treatment;
- the actual frames are inspected, including first and last usable frames, source-native crop, privacy, legibility, and unwanted text or logos;
- the first 0.5 seconds pass the identification test and the loop or exit does not expose an irrelevant tail;
- the candidate passes the distinction between contextual material and proof;
- the director explicitly marks it `selected` and records why it beat the other candidates.

Do not treat provider search metadata as a license grant. If the license cannot be verified, mark the candidate `blocked`; use the score fallback.

## Direct capture rules

`real_ui` and `source_evidence` must be captured from the actual authoritative or authorized surface. Show enough context, action, changed state, and held result to support the score's exact claim. Use an anonymous/public session where possible. Exclude private account chrome, notifications, prompts, local paths, debug state, and unrelated tabs.

For short-form output, a capture is raw evidence, not a finished scene. Establish provenance quickly, crop to one decisive target, and leave. Do not ask the viewer to read a repository page, README, article, or document body. A static dense page held beyond roughly 2-4 seconds requires a specific inspection task and a measured attention cue.

For a document, preserve title, author or issuing organization, date, and the exact supporting scope when needed. Do not crop a source to imply more than it establishes.

## Optional semantic search paths

### Fast stock shortlist

When the local OpenMontage checkout is available, run its `direct_clip_search` through the bundled wrapper. It can search providers and download a short list with thumbnails, but it has no CLIP ranking and is not a selector.

```bash
python scripts/collect_media_candidates.py stock \
  --upstream "C:/path/to/openmontage" \
  --output-dir "C:/project/assets/candidates/d04" \
  --slot-id d04-mechanism-context \
  --query "person overwhelmed by many browser tabs" \
  --kind video --clips-per-query 3 --orientation landscape
```

Use a concrete visual situation. Search two to three alternatives only when the first query family is genuinely ambiguous. Inspect the generated thumbnails and source metadata, then write the ledger before any selection. The legacy corpus/CLIP path may be used only when available and genuinely needed for a large candidate pool; it remains a recommender, never an editor.

### GIF shortlist

Use GIFs as deliberate 0.5-2.0 second reaction carriers, never as wallpaper or factual evidence. The wrapper records several Giphy metadata candidates without selecting one:

```bash
python scripts/collect_media_candidates.py gif \
  --output-dir "C:/project/assets/candidates/d09" \
  --slot-id d09-reaction \
  --query "quiet skeptical reaction" --limit 3 --download-previews
```

`--download-previews` stores only review MP4s and their hashes; it still selects nothing. Verify the platform terms, creator/source context, and intended distribution rights before production use. Inspect the actual frames, choose an exact loop or exit, and transcode the selected asset to a silent constant-frame-rate production clip. Do not use a movie or television clip merely because it is a meme; it needs its own rights clearance.

## Generated editorial metaphor

Use generated imagery only when the score states a conceptual job that a real source cannot perform. Keep the image source-native in the sense that it reads as an illustration, not faux UI or documentary footage. Avoid invented logos, readable pseudo-text, dashboards, and screenshots. Write a ledger entry with `material_kind: generated_editorial_metaphor`, model or tool, creation date, conceptual label requirement, and `must_not_imply` list.

## Handoff

Pass the selected assets and full candidate ledger to `aianback-webcam-split-montage` or the named compatible execution pipeline. The execution layer may reject a candidate for technical, source, license, crop, or privacy failure. It must return the decision to the director instead of silently replacing it or filling the interval.
