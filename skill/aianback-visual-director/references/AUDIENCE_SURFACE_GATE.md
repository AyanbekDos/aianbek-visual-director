# Audience-surface gate

## Purpose

Apply the `review-public-copy` discipline to the entire film surface, not only to captions. A technically correct score may still expose backstage AI context, unexplained implementation language, private UI state, or labels that make sense only to the production team.

Use `$review-public-copy` when it is installed. This reference keeps a standalone Visual Director installation fail-closed and defines the score fields that record the result.

## Surface scope

Review all material a viewer can perceive:

- locked speech and captions;
- authored `onscreen_copy`;
- source crops, visible URLs, filenames, tabs, account chrome, notifications, and cursor targets;
- labels inside mechanisms and fact cards;
- real UI states and documents selected as evidence;
- the meaning created by a cut from one source to another;
- title, thumbnail, description, and CTA when they are part of the project handoff.

Locked speech and captions remain immutable. If they fail the gate, record a locked conflict and block release instead of silently rewriting them.

## Review loop

1. Write the public facts the viewer actually needs.
2. Write the backstage details that must stay out: conversation history, prompts, internal filenames and paths, agent instructions, debug state, credentials, private account data, production notes, and claims that an unfinished action already happened.
3. For every viewer-state phase, name the question a first-time viewer is likely to ask next.
4. Check that the chosen carrier answers that question with public evidence or a clear explanation. Do not paste the team's answer to a different internal question.
5. Run the zero-context test: a smart viewer who has seen none of the production conversation must understand what the frame is, why it appears now, and what conclusion its evidence supports.
6. Run the 0.5-second identification test on every active upper-stage carrier. A scrolling viewer should recognize the material and its immediate job without reading a full webpage or document.
7. Check repetition and dead-stage runs. One source must not recur as wallpaper, and an empty persistent upper stage must not run longer than 1.2 seconds.
8. Run the `review-public-copy` context-leak scanner over every text-bearing artifact available at this stage. A zero finding count is only a scanner result, not editorial approval.
9. Review the complete sequence semantically. Return `PASS` only when no internal conversation is required to understand it and no backstage detail leaks through wording, crop, UI state, or juxtaposition.

## Score result

Record one `audience_surface_gate` object:

- `status`: `pending`, `pass`, or `blocked`;
- `review_skill`: `review-public-copy`;
- `reviewed_decision_ids`: every decision assessed as part of the whole film;
- `zero_context_test`: `pending`, `pass`, or `blocked`;
- `context_leak_scan.status`: `pending`, `pass`, `blocked`, or `not_applicable`;
- `context_leak_scan.targets`: exact local artifacts scanned;
- `context_leak_scan.findings`: unresolved findings only;
- `audience_questions`: the material questions the finished sequence answers;
- `backstage_exclusions`: project-specific details forbidden from the audience surface;
- `required_resolutions`: concrete work still required before the gate can pass.

A `pass` requires every decision id, a passed zero-context test, a passed scan with at least one target, non-empty audience questions and backstage exclusions, no findings, and no required resolutions.

## Handoff rule

Do not hand a score to capture or rendering while this gate is pending or blocked. After acquisition, rerun the gate over the actual crops, UI states, labels, captions, title surfaces, and representative final composite frames. New material can introduce a leak even when the score-stage intent passed.
