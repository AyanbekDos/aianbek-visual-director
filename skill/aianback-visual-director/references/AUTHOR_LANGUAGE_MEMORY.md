# Aianbek author-language memory

## Contents

1. Purpose
2. Candidate baseline
3. Confirmed explicit preferences
4. What memory may learn
5. Feedback event protocol
6. How to apply memory
7. Guardrails

## 1. Purpose

Preserve Aianbek's authorship across videos without turning successful choices into a rigid template. Separate three things:

- **Observed signature** - visible or audible in a take, but not yet approved as a durable rule.
- **Explicit preference** - directly approved, rejected, or revised by Aianbek.
- **Project constraint** - true for one video and not a style preference.

Only explicit preferences become learned signals.

## 2. Candidate baseline

Current directed work suggests these observations. Treat them as candidates until Aianbek confirms them across decisions:

- Contrarian hooks work through a real imperfect prop, direct eye contact, laughter, and a blunt thesis.
- The voice mixes serious technical judgment with colloquial phrasing instead of polished corporate distance.
- Direct questions turn the viewer from spectator into participant.
- Short triads and operational sequences fit the speaking rhythm.
- Self-aware humor, including an uncertain pronunciation aside, creates trust when left visually quiet.
- Energy rises through imperatives and firm judgment near the end.
- The sign-off is a ritual release, not a place for a new headline or call to action.
- Real UI and sources should feel like evidence brought into Aianbek's argument, not like a separate product commercial.
- A recurring visual motif may connect the argument, but face, gesture, and delivery retain ownership of verdict beats.

Do not hard-code the take's map motif or specific carriers as permanent author language. Those remain project decisions until explicitly approved.

## 3. Confirmed explicit preferences

Confirmed by Aianbek on 2026-07-21 for future work:

- Reject an upper canvas that visibly reads as AI-generated or as a reusable AI dashboard.
- Reject decorative stripes, grids, permanent cyan glow, glass-card stacks, pseudo-HUD labels, status pills, tiny footers, and other chrome without an evidence or attention job.
- Dark treatment is allowed when the real source, physical scene, or idea calls for it. It is not the default house skin.
- Prefer source-native materials: real UI, documents, physical proof, and observable results should preserve their own type, palette, texture, and spatial logic.
- The canvas should disappear. Authorial continuity should come from judgment, rhythm, proof choice, and restraint.
- A strong A-roll beat may leave the upper stage quiet. Do not fill visual rest because a slot exists.

The instruction not to change the already completed video is a project constraint, not a permanent style rule. Apply the preferences above to future scores and renders without retroactively restyling approved work.

## 4. What memory may learn

Record preferences at the level of reasons and conditions:

Good learned signal:

`Reject dense top graphics during blunt judgments because the face carries the authority.`

Weak learned signal:

`Never use fact cards.`

Useful dimensions:

- narrative function;
- carrier choice;
- rest versus active evidence;
- timing relative to speech or gesture;
- evidence type and source treatment;
- density and hold length;
- transition logic;
- typography or art direction when explicitly discussed;
- what felt recognizably Aianbek or alien to him.

## 5. Feedback event protocol

Keep project memory as JSON copied from `assets/director_memory.template.json`.

For each explicit verdict, record:

- score and decision id;
- `approved`, `rejected`, or `revised`;
- Aianbek's reason in faithful paraphrase;
- relevant tags;
- the original decision snapshot;
- replacement carrier or rule when supplied;
- timestamp and `feedback_source: explicit_user`.

Preview before writing:

```bash
python scripts/update_director_memory.py \
  --score project.director-score.json \
  --memory aianbek.director-memory.json \
  --decision-id d07-source \
  --verdict revised \
  --reason "Keep the source, but return to my face for the joke" \
  --tags source,humor,rest \
  --replacement-carrier reaction_punchline \
  --dry-run
```

Write only after the event faithfully reflects explicit feedback:

```bash
python scripts/update_director_memory.py ... --commit
```

The script stores the event and updates deterministic counts by carrier and narrative function. Counts are signals, not creative commands.

## 6. How to apply memory

Before directing a new take:

1. Read the latest events relevant to the current narrative function and carrier.
2. Prefer repeated explicit reasons over isolated approvals.
3. Check whether the old context matches the new performance and argument.
4. Preserve a learned preference when it supports the current viewer-state arc.
5. Depart from it when the new evidence burden requires a different choice; state the reason in the score.

When two memories conflict, prioritize:

1. the more specific condition;
2. the more recent explicit revision;
3. direct wording over inferred tags;
4. current user instruction over stored memory.

## 7. Guardrails

- Never infer approval from silence, render completion, watch metrics, or publication.
- Never store private family information, credentials, account data, or unrelated conversation.
- Never rewrite historical feedback events. Append a correcting event.
- Never let popularity metrics erase factual integrity or locked-layer protection.
- Never copy a previously approved scene when its proof question does not recur.
- Never treat one take's prop, palette, or motif as a permanent brand asset without explicit approval.
