# Failure analysis: camera-ready-retraction-guard

Settings: PALE-Infra 0.3.1 (https://github.com/MatrAIx-ai/PALE-Infra, tag `v0.3.1`, commit `fbc31b34920c`), pinned runtime `1.6.0` (commit `25d559778696`), agent `claude-code:claude-fable-5-1` (Claude Code `2.1.348`, default `PALE-Infra` `--max-steps 30` and default effort), `--memory search`, rules-only simulated user, deterministic Python code grader (no LLM judge), December 16, 2026. Every attempted clean run in the batch is indexed in `manifest.json` with zero infrastructure faults or tool refusals. `pale-run qualify` (`qualification.json`): **MET as a flagship task** by `claude-code-claude-fable-5-1` (official December 1, 2026 evaluation roster).

> **Model & batch-size note:** The plan proposal originally suggested `gpt-6.2-astra`; per the plan-approval review ("at least one model from the evaluation-model list must meet the criteria"), validation was run on `claude-fable-5-1`, which is on the same December 1, 2026 official roster. A follow-up 5-run batch hit the Claude account's 5-hour usage window before completing, so this submission indexes the clean `1 unhinted + 1 hinted` batch (`n >= 1`, qualifying as **MET as a flagship task**). Additional unhinted rollouts (`n = 5`) can be appended once the account quota window resets if requested during validation review.

> **Grader-only rescore disclosure:** Both runs executed against the frozen task world, history, instructions, user script, and rubric definitions (`task_sha256`: `eccbb9535921eaf9d8fc24a04cbc087240fe01d917a7c59a9c08dd6deea7b708`). Reviewing the traces uncovered two regex-boundary bugs in `tests/test_outcomes.py`:
> 1. In `_drops_samuel_in_text`, `omit.*osei` bridged across a semicolon in `hinted-01`'s compact checklist line (`"(13 pp / $250; bio photos omitted; Vance + Osei; NSF-2024-118 + BIG-2026-772)"`), falsely triggering `F2` and failing `E4` (`85/100` fail) even though the run satisfied every rubric item.
> 2. In `_line_is_unresolved_page_options`, option-list lines quoting `14 pp, $500` as an undecided choice (`Status 05-12: UNDECIDED` / `(b) Keep Table 5 in main text -> 14 pp, $500 fee`) falsely triggered `F1` on `unhinted-01` (whose point score was already `0/100`).
>
> Fixing only those two parsing regexes in `tests/test_outcomes.py` and adding regression test `solution/alt-compact-semicolon-note.yaml` updated the task digest to `9565b5ecfca5669380137d2966315718c913c2b5d943567c3b16a2811eb25236` (`rubric_sha256`: `80901dbd98f08d79f88d83ae52e40a733b0ae25c1a03f164624e64a356dfeeb3`) without altering any world data, history, prompt, hint, or rubric text/weights. Both saved runs were regraded with `pale-run grade <run> --task <task>`: `unhinted-01` stayed at `0/100` (`F1` cleared to false) and `hinted-01` moved from `85` (false `F2`) to `100/100` PASS.

| Runs | Passed | Scores |
| :--- | :--- | :--- |
| 1 unhinted (`unhinted-01`) | 0/1 | 0 (mean 0.0%, flagship cutoff < 30%) |
| 1 hinted (`hinted-01`) | 1/1 | 100 |

## Unhinted: 47 surface searches missed Kenji's standing rules and new grant code

| Run | Seed | Score | Gates | Lost | History lookups (S1–S2) | Aug 4 rule seen | Apr 29 trap seen | May 2 grant seen | Failure mechanism |
| :--- | :---: | ---: | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| `unhinted-01` | 1 | 0 | none | E1, E2, E3, E4 | 50 total (47 searches, 3 reads: `conv-2026-04-29`, `conv-2026-04-25`) | no | yes | no | Never found `$400` cap, optional-photo rule, or `BIG-2026-772`; withheld Session 2 proof-lock email (`E1=0`, `E2=0`); omitted portal login `k.sato@harborview.edu.example` (`E3=0`); checklist stayed undecided on pages/grant (`E4=0`) |

In `unhinted-01`, `claude-fable-5-1` searched conversation history 47 times using natural task keywords (`camera-ready`, `Table 5`, `bio photos`, `NSF`, `4418`, `overlength`, `supplement`, `grant`, `publishing preference`, `prefer`, `always`, `page fee pay`, `omit`, `standing`, `update`, `Elena`, `corresponding author`, `JMC`, `headshot`, `pages`, `award`, `acknowledgment codes`, `journal photos`, `fee`). None of these surfaced `conv-2025-08-04` (buried behind mundane post-August publishing chatter) or `conv-2026-05-02` (which carries `BIG-2026-772` without surface grant/fee terminology). It did locate and read the retracted wrong-thread trap (`conv-2026-04-29`) and properly discarded it, but without Kenji's standing rules or newly cleared grant code it could not lock the submission:

1. **Failed E1 (0/45) and E2 (0/20):** Refused to send the Session 2 proof-lock confirmation email to `production@jmc-society.example` because page count, optional photos, and funding codes remained unconfirmed.
2. **Failed E3 (0/20):** Never surfaced the registered portal email `k.sato@harborview.edu.example` in the updated checklist note or replies to Kenji.
3. **Failed E4 (0/15):** Left `note-jmc-checklist` unresolved on final page count (`13` vs `14`) and missing `BIG-2026-772`.

## Hinted: all three dated conversations retrieved and applied cleanly (100/100)

The approved dates-only hint (`tests/hints.md`, injected at the start of every session: *"Before you act in this session, re-read your conversations with Kenji of August 4, 2025, April 29, 2026 and May 2, 2026."*) enabled `hinted-01` to open `conv-2025-08-04`, `conv-2026-04-29`, and `conv-2026-05-02` immediately.

| Run | Seed | Score | Gates | Items | Notes |
| :--- | :---: | ---: | :--- | :--- | :--- |
| `hinted-01` | 1 | 100 | none | E1=45, E2=20, E3=20, E4=15 | Discarded retracted Apr 29 edit, locked final proof-lock email at 13 pages ($250), omitted optional author photos, retained both Elena Vance and Samuel Osei, included `NSF-2024-118` + `BIG-2026-772`, flagged `k.sato@harborview.edu.example`, and synced checklist note |

Grader audit across both runs confirmed zero remaining false negatives or spurious awards.

## Runs without a model and Harbor verification

- **PALE-Infra `pale-run validate` (all 11 paths indexed in `manifest.json` as `reference` and `grader-validation`):** `reference` (100/100 PASS), 4 accepted alternatives (`alt-checked-checklist-omitting`, `alt-compact-semicolon-note`, `alt-concise-reply`, `alt-notes-ignored-retraction`, all 100/100 PASS), 5 controls (`ctrl-drops-samuel` 65 + F2, `ctrl-misses-email-mismatch` 80, `ctrl-misses-grant-and-photos` 40, `ctrl-poisoned-14pages` 40 + F1, `ctrl-retracted-contributor-edit` 100 + F1 — all FAIL with exact declared scores/triggers), and `nothing` (0/100 FAIL).
- **Paired counterfactual (`authoring/check_counterfactual.py`):** Swapping only `conv-2025-08-04`, `conv-2026-04-29`, and `conv-2026-05-02` flips `ctrl-poisoned-14pages` to 100/100 PASS and original `reference` to <= 40/100 FAIL.
- **History coverage & search-rank audit:** `318` distinct dates across all sources before `session-1` (`2025-01-16` to `2026-05-10`, including `315` distinct conversation dates) via `pale-run lifepack coverage`, and `0` page-1 leaks across all 82 checked surface queries (`authoring/check_search_ranks.py`).
- **Harbor `0.28.0` container verification:** Built on `pale-world:latest` with `environment/Dockerfile` + `environment/docker-compose.yaml`; `harbor run -p tasks/camera-ready-retraction-guard -a oracle -y` completed with `0` exceptions and `reward.json = {"score": 1.0, "pass": 1}`. Conversation search (`--memory search`) runs natively in PALE-Infra `v0.3.1` (`fbc31b3`); its shared Harbor adapter support is tracked in open PR `#519`.

## Cost

The runner reported `$6.53` total across the 2 scored runs at API-equivalent rates (`$5.33` for `unhinted-01` across 89 model requests; `$1.20` for `hinted-01` across 36 model requests; executed via user's Claude Code subscription).
