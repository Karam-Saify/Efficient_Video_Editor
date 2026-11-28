# Studio decisions log
Spec: `company/handoffs/STUDIO-founder-spec.md` (§7B better-idea clause, §7D two-options rule, §7E market pains). Build record: ADR-0027. Contract: `company/handoffs/STUDIO-contract.md`.

<!-- Write ONLY under your own "## H-00NN" heading, replacing its placeholder line (parallel branches then merge cleanly).
     Entry format (§7B): **D-<brief>-<n> <title>** · Spec said → Chose → Why → Evidence (measured; criterion named) → Revert.
     Tag "CONTRACT CHANGE" if the entry changes STUDIO-contract.md. Two-options entries (§7D): A vs B, taps, feedback, RTL, pick. -->

## Operator (ADR-0027)
- **D-OP-1 Public port → access link.** Spec said: "open forwarded port (public)". → Chose: a public port is still allowed, but the app asks for a per-install link token (`?k=…`, no sign-up), and only the Founder's explicit `make studio-public` makes the port public. → Why: a public Codespace URL lets anyone who has it upload media (privacy guardrail §7H) and spend the Claude budget (§7H budgets). → Evidence: GitHub Codespaces "public" visibility requires no sign-in (E0, product docs). The token adds 0 taps because it is inside the printed link. → Revert: `STUDIO_AUTH=off`.
- **D-OP-2 Agent 7 split by position.** Spec said: "7 product+engineering". → Chose: H-0044 product-lead (trend library, fake-door copy) and H-0043 engineering-lead (ideas/content code). → Why: each position owns its own question (CONSTITUTION §4). → Evidence: 8 briefs, at most 7 running at once, because H-0039 starts after H-0037. → Revert: none needed.
- **D-OP-3 "Updated weekly" label.** Spec said: label "Based on curated trends, updated weekly". → Chose: the label shows the library's real `updated` date until a weekly-refresh owner exists in TRACKER. → Why: the honesty guardrail (§7H); there is no weekly process today. → Evidence: TRACKER has no refresh row (2026-11-28). → Revert: switch the copy once that row is Done.
- **D-OP-4 Interrupted sprint folded in.** Spec said nothing about it. → Chose: the S-16, S-19, S-20 and S-25 WIP become the starting point of H-0043, H-0042, H-0040 and H-0043. → Why: one implementation per feature, no duplicated work. → Evidence: ADR-0027 context (worktree diffs checked 20:54 UTC). → Revert: ADR-0027 reversal plan.
- **D-OP-5 Segmentation library left open.** Spec said: "MediaPipe Selfie Segmentation". → Chose: H-0041 compares MediaPipe with one alternative before committing. → Why: `pip install --dry-run mediapipe` (1.2.3) pulls `opencv-contrib-python` next to the pinned `opencv-python`, and both ship `cv2`, which can break scenedetect. → Evidence: dry-run output, this session. → Revert: H-0041's entry names the choice.

## H-0037 creative-lead (UX: two options each for layout, panel, undo/history, export; market pains → design choices)
_(H-0037 writes here)_

## H-0044 product-lead (trends, fake doors, labels)
_(H-0044 writes here)_

## H-0038 backend
_(H-0038 writes here)_

## H-0039 web frontend
_(H-0039 writes here)_

## H-0040 look (lighting, zoom, animation, overlays)
_(H-0040 writes here)_

## H-0041 fx (background, voice-over, SFX)
_(H-0041 writes here)_

## H-0042 stills, logo, photos
_(H-0042 writes here)_

## H-0043 ideas, content, waitlist
_(H-0043 writes here)_

## Critique round (§7G) and review
_(H-0045 / H-0046 write here)_
