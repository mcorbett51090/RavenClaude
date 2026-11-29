# Changelog — ai-coding-model-guidance

## [0.3.25] — 2026-11-29

### Changed

- Codex default moves to **GPT-6.2 Sol** (`gpt-6.2-sol`) and the flagship to **GPT-6.2 Astra** (`gpt-6.2-astra`), both released 2026-11-17 and listed on the Codex models page (fetched 2026-11-29). Lineup gains both rows with prices and sources; GPT-6.1 Sol and GPT-6 Astra are marked prior and still listed. `codex-model-strategist` now starts at GPT-6.2 Sol.
- Grok re-checked: Grok 4.7 is still the flagship. Copilot's live model list adds GPT-6.2 Astra, GPT-6.2 Sol and Gemini 4 Neon; the supported-models docs page has not caught up, so those are marked verify-at-use.

## [0.3.24] — 2026-11-16

### Added

- `knowledge/coding-agent-compute-placement.md`: where Copilot, Codex, and a Cursor cloud agent run, and which of those paths occupy a GitHub Actions runner. Dated 2026-11-16. Not a model-lineup change. The levers playbook points at it.

## [0.3.23] — 2026-11-16

### Changed

- Lineup re-verified against vendor docs (last verified 2026-11-15; pages fetched 2026-11-16). Decision-tree leaves are now Haiku 5.5 / Sonnet 5.5 / Opus 5.5, GPT-6 Luna / GPT-6.1 Sol / GPT-6 Astra, and grok-4.3 / grok-4.7. Codex-Spark is retired. Grok 4.1 Fast is no longer listed. Copilot's October 19, November 16, and December 14 deprecation waves are recorded, including the Grok 4.5 conflict between the completion post and the supported-models page.

## Unreleased

- Deep-layer **coding-agent levers playbook** + HARD GATE link from quota-exhaustion tree/skill; tree unchanged as gate.
- The playbook stop rule names RavenClaude's `VERDICT: STOP` at the block cap.

## [0.3.22] — 2026-11-05

### Changed

- Coding-agent levers playbook: an explicit DONE / NOT DONE checklist under scope. End the turn when every line passes. Do not ask if the work is done.


Versioning is semver; bump on every user-visible change and keep it in sync with the catalog entry in `.claude-plugin/marketplace.json`.

## [0.3.21] — 2026-10-09

### Changed

- Codex cost tree: reasoning effort raises latency and token usage (per-token price unchanged) — atlas ENH-051.
- Copilot Chat modes → Agent / Plan / Ask + custom agents; Grok Build worktree isolation described as opt-in; Codex strategist / lineup wording for GPT-6 and Grok 4.7.

## [0.3.20] — 2026-09-23

### Changed

- **Weekly research-sweep corrections (docs-verified 2026-09-23 via GitHub changelog + tech-press, several confirmed via WebSearch).** GPT-6 Astra is GA (2026-09-04, GitHub Copilot) — corrects the 2026-08-13 "held OUT, not confirmed GPT-6" note. GPT-6 Sol and Luna shipped 2026-09-22 (ChatGPT Work/Codex/API). Grok 4.7 shipped 2026-09-21, superseding Grok 4.6 as flagship. Claude Fable 5.1 (2026-09-01) and Opus 5.5 (2026-09-22) are now in GitHub Copilot, with Opus 5.5 the top Copilot Claude option. Copilot deprecates Gemini 3.7 Flash, GPT-5.5, GPT-5.4, GPT-5.4 mini, GPT-5 mini, and Grok 4.5 on 2026-10-19. Vendor-neutral decision tree + Codex/Grok tables updated to the new lineup.

## [0.3.19] — 2026-09-20

### Changed
- **DOC adapt (UNVERIFIED):** Copilot auto-tiers efficiency/balance/intelligence mapped to decision-tree leaves ([verify-at-use · coding-factory ADAPT P0]).

## [0.3.18] — 2026-08-31

Scheduled research-routine sweep (17 days since 0.3.15) — folded into
`knowledge/cross-tool-model-lineup-2026.md`: **xAI/Grok became a fifth vendor in the GitHub
Copilot picker** (Grok 4.6 GA'd in Copilot 2026-08-14, rolling out to Pro/Pro+/Max/Business/
Enterprise across 8 surfaces, off by default for Business/Enterprise). Passed a usefulness
panel, a detailed-review panel, and independent grounding re-verification; `WebFetch` was
network-blocked this session so the finding carries `[verify-at-use]`. Two other candidate
findings from the same sweep were dropped: a GPT-5.4/GPT-5.4-mini Codex-retirement finding
(a concurrent session shipped the same fact with better primary sourcing as 0.3.17 — see
below, not duplicated here) and a GPT-5.6 Sol promotional price cut, rejected by the
usefulness panel as too ephemeral to hardcode.

## [0.3.17] — 2026-08-31

Scheduled news-sweep **refresh** — folded into `knowledge/cross-tool-model-lineup-2026.md`.
**Codex GPT-5.4 / GPT-5.4-mini retirement:** OpenAI retires both from **Codex on 2026-08-31 for
ChatGPT-account sessions only**; they remain available on the **direct OpenAI API and Codex
API-key sessions** (unaffected). Migration for ChatGPT-auth Codex use: `gpt-5.4→gpt-5.6-terra`,
`gpt-5.4-mini→gpt-5.6-luna`. The Codex table row moved from "Current, not deprecated" to a
surface+auth-scoped retirement warning (not full strikethrough — the model is still callable on
two surfaces), correcting the 2026-08-14 sweep's "OpenAI/Codex rows unchanged" note. Copilot-surface
GPT-5.4 mentions left unchanged (different surface). Mermaid trees + closed-world list unchanged.
Primary: @OpenAIDevs + openai/codex Discussion #17038. **Deferred:** a secondary-only 2026-07-30
GPT-5.6 Luna −80% / Terra −20% price cut (no verified absolute numbers — both panels: DEFER).
Reviewed by two expert panels (usefulness 3/3 useful; detailed review 3/3 ship). **Migration:**
none — knowledge-file content only.

## [0.3.16] — 2026-08-27

Research-sweep **refresh** of `knowledge/cross-tool-model-lineup-2026.md` — folded in the **Gemini
_Flash_ lane in the GitHub Copilot picker** the 2026-08-13/14 review missed: **Gemini 3.7 Flash GA in
Copilot 2026-08-13** (same-day as the prior sweep stamp) and **Gemini 3.6 Flash 2026-07-21**.
**Secondary-sourced** — github.blog 403s automated fetch, so availability rests on the dated primary
changelog URLs + GitHub's official X post, and the reported $0.75/$3.75 intro pricing is secondary; both
availability and pricing ship with `[verify-at-use]`, not primary-verified. No model-tier default
changed. Closed-world list unchanged. **Migration:** none. Reviewed via a 3-seat usefulness panel + a
detailed-review pass (recorded in the PR).

## [0.3.15] — 2026-08-14

Substrate-tier refresh — Grok Build CLI default is **Grok 4.6**; **Grok 4.5** remains the selectable balanced rung. Adapter `fast`/`balanced` share `grok-4.5` and diverge on `effort` + `perspective` (CLI probe: `grok-build-0.1` / `grok-4.3` are unknown model ids). Codex live three-rung is GPT-5.6 Luna / Terra / Sol (pro = `reasoning.mode`, not a `*-pro` slug). Copilot Claude `top` = Opus 5. Decision-tree leaves retargeted. `[verify-at-use]`.

## [0.3.14] — 2026-08-13

Research-sweep **refresh** (Tier-A weekly news sweep; 4 weeks since 0.3.13) — folded into
`knowledge/cross-tool-model-lineup-2026.md`. Grok 4.6 is the new xAI flagship (GA 2026-08-12;
aggregator-tier secondaries, stronger `[verify-at-use]`). Kimi K3 GA in Copilot 2026-08-06
(Fireworks AI; supersedes K2.7). Claude Opus 5 in Copilot 2026-07-24 (Copilot-surface fact only).
MAI-Code-1-Flash deprecated 2026-09-10 → MAI-Code-1.1-Flash. Copilot Sept-1-2026 deprecations
recorded. Default-model-enablement policy effective 2026-08-26. Closed-world: GPT-5.7 still
fictional; Astra held out. Mermaid leaves unchanged. **Migration:** none.

## [0.3.13] — 2026-07-17

Research-sweep **addition** (Tier-A weekly news sweep) — **xAI Grok 4.5 announced/GA 2026-07-08**, a gap the 2026-07-11 sweep left open because it refreshed the OpenAI/Copilot rows but explicitly **carried the Grok row forward from 2026-06-17** (30+ days stale on this Tier-4 file's own clock). Updated `knowledge/cross-tool-model-lineup-2026.md`: (1) added **Grok 4.5** as the **current Grok flagship** above 4.3 — reportedly GA the same day in Grok Build CLI / Cursor (all plans) / the xAI console+API at **$2 in / $6 out** per Mtok, context window **not** yet primary-confirmed; Grok 4.3 re-labelled "prior flagship, still selectable." (2) Annotated the **grok-build-0.1** row + Grok Build bullet that secondary reporting says the CLI is **now powered by Grok 4.5**, carried with `[verify-at-use — confirm the CLI's active model]` (the prior beta SKU and the new flagship may coexist per build). (3) **Closed-world fix (highest-value line):** the anti-hallucination rule used **"Grok 4.5?"** as a *fictional* SKU example — 4.5 is now real, so leaving it would train agents to deny a real model; swapped to the still-fictional **"Grok 5?"** (direct precedent: the 2026-07-11 GPT-5.6→GPT-5.7 example swap) and added 4.5 to the real dense-name list. Header re-dated to 2026-07-17 + a **2026-07-17 sweep note**; Sources line gained three Grok 4.5 secondaries. All Grok 4.5 numbers are **secondary-sourced** (xAI primary pages 403 automated fetch — the file's documented standard for this row) with dated `[verify-at-use]` riders — **not** vendor-confirmed. Vendor-neutral Mermaid decision-tree leaves that name "Grok 4.3" left **unchanged** (framework-level, not churned; 4.3 stays selectable — mirrors the 2026-07-11 GPT handling). Citation gate (`scripts/check-lineup-citations.py`) green. **Panels:** usefulness → USEFUL 3/3 (high/high/high); detailed review → APPROVE + APPROVE_WITH_CHANGES + APPROVE (no REJECT, no disagreement → no tiebreak) — the one required change applied (header "GA" softened to "announced/GA" + "secondary-sourced" to match the body's hedge). Sources: [Axios scoop (2026-07-08)](https://www.axios.com/2026/07/08/spacexai-grok-new-model), [FullStack Labs](https://www.fullstack.com/labs/resources/blog/grok-4-5-a-closer-look-at-xais-latest-model), [AI Business](https://aibusiness.com/generative-ai/musk-s-xai-launches-grok-build-take-claude-code-codex). **Migration:** none — knowledge-file content only.

## [0.3.12] — 2026-07-11

Research-sweep **correction** (Tier-A weekly news sweep) — **OpenAI GPT-5.6 Sol/Terra/Luna went PUBLIC GA on 2026-07-09**, so the 0.3.10/0.3.11 "limited preview / launch announced" framing in `knowledge/cross-tool-model-lineup-2026.md` had become a factual defect (a "preview" tag on a GA model, and GPT-5.6 absent from the Copilot section). Updated: the three Codex GPT-5.6 rows moved **preview → GA** with pricing added (Sol ~$5/$30, Terra ~$2.50/$15, Luna ~$1/$6 per Mtok — **tech-press-secondary, openai.com 403s automated fetch; carried with `[verify-at-use — price secondary-sourced]`, not vendor-confirmed**); a new **GitHub Copilot GPT-5.6 bullet** (GA 2026-07-09, admin-gated off by default, scoped by surface+plan+date per house opinion #3 — Sol on Pro+/Max/Business/Enterprise, Terra/Luna on Pro/Pro+/Max/Business/Enterprise) + the Copilot coding-agent snapshot row; the Copilot **CLI** task-based auto model selection (2026-07-01); the **Codex-into-ChatGPT-desktop-app merge** (2026-07-09) noted as a surface change; the **GPT-5.5 row re-scoped** to point at GPT-5.6 Terra/Sol as the newer default; header re-dated to 2026-07-11 + a **2026-07-11 sweep note**. Mermaid decision-tree leaves intentionally left at GPT-5.5 (framework-level, not churned) with an explicit reconciliation note. Closed-world: GPT-5.6 real, GPT-5.7 remains the fictional example. Citation gate (`scripts/check-lineup-citations.py`) green. **Panels:** usefulness → USEFUL 2/2 (0.95, 0.82); detailed review → APPROVE_WITH_CHANGES 2/2 (0.85, 0.72) — no disagreement, no tiebreak needed; all required changes applied (header past-tense recast, tree/table reconciliation, Copilot snapshot row). Sources: [OpenAI GPT-5.6](https://openai.com/index/gpt-5-6/), [GitHub Copilot GPT-5.6 changelog 2026-07-09](https://github.blog/changelog/2026-07-09-openais-gpt-5-6-sol-terra-and-luna-are-now-available-in-github-copilot/), [TechCrunch 2026-07-09](https://techcrunch.com/2026/07/09/openai-launches-its-new-family-of-models-with-gpt-5-6/). **Migration:** none — knowledge-file content only.

## [0.3.11] — 2026-07-08

Research-sweep **addition** (Tier-A weekly news sweep) — **Claude Sonnet 5 went GA in GitHub Copilot on 2026-06-30**, a gap the same-day 0.3.10 sweep of this file left open (it added GPT-5.6 / Kimi K2.7 / Copilot-Auto but not Sonnet 5, and the sibling `claude-app-engineering` 0.9.10 added Sonnet 5 only to the Claude capability map). Updated `knowledge/cross-tool-model-lineup-2026.md`: added the Sonnet 5 Copilot changelog citation to the Sources line, inserted **Sonnet 5 (GA in Copilot 2026-06-30, gradual rollout)** into the Copilot coding-agent snapshot row (ahead of Sonnet 4.6, which coexists during the rollout), added a **2026-07-08 Sonnet-5-in-Copilot sweep note** (GitHub Changelog primary; rollout to Pro/Pro+/Max/Business/Enterprise under ZDR; corroborated via WebSearch as github.blog 403s automated fetch), and noted it in the header. The vendor-neutral decision tree's **`Sonnet-class` balanced-default anchor was deliberately left as a class label** (not swapped to a SKU), and **no Claude specs/pricing were imported** (single-source-of-truth stays in the claude-app capability map; house opinion #8). Citation gate (`scripts/check-lineup-citations.py`) green. Panels (from PR #599, before rebase): usefulness → USEFUL 3/3; detailed review → REJECT-as-premised (unverified Copilot surface); **tiebreak → PASS** after this session verified Sonnet 5 IS GA in Copilot (GitHub Changelog 2026-06-30). Rebased onto main after the concurrent 2026-07-08 sweeps landed — the redundant claude-app-map half of the original PR was dropped as superseded; only this net-new ai-coding addition remains. (0.3.10 was the 2026-07-08 GPT-5.6 Sol/Terra/Luna + Kimi K2.7 + Copilot-Enterprise-Auto sweep.) **Migration:** none — knowledge-file content only.

## [0.3.9] — 2026-07-01

Research-sweep **correction** (Tier-A weekly news sweep) — **Fable 5 / Mythos 5 export controls LIFTED 2026-06-30; access restoring from 2026-07-01** (the fan-out sibling of `claude-app-engineering` 0.9.6). `knowledge/cross-tool-model-lineup-2026.md` carried the suspension as current status; updated the live assertions (header `Last reviewed`, the coding-agent table row, the Fable 5 Copilot bullet, the free-window parenthetical) to "controls lifted / access restoring — confirm Fable 5 is selectable on your Copilot tenant before relying on it; interim, Opus 4.8 stays the top Copilot Claude option," and added a **2026-07-01 sweep note** that supersedes the older dated "remains suspended" notes (kept as the historical record). Restored access bills usage credits (free promo ended 2026-06-22). `[verify-at-use — restoration in progress]`. Panels: usefulness → USEFUL; detailed review → APPROVE. **Migration:** none — knowledge-file content only.

## [0.3.8] — 2026-06-23

Version bump previously unlogged here; the change that set `0.3.8`:

- chore(ai-coding,claude-app): 2026-06-23 lineup freshness sweep — Fable 5 free window elapsed + suspension re-verified

## [0.3.7] — 2026-06-21

Research-sweep refresh (re-dated 2026-06-21) — two non-Claude churns folded into `knowledge/cross-tool-model-lineup-2026.md` on top of the 2026-06-17 Grok Build addition and the 2026-06-13 Fable 5 suspension (both unchanged): (1) **OpenAI GPT-5.3-Codex and GPT-5.2/5.2-Codex deprecated** — new API requests end 2026-06-30, full shutdown 2026-12-31; flagged in the Codex table like the `grok-code-fast-1` retirement, GPT-5.5 the migration target; decision-tree leaf updated. (2) **MAI-Code-1-Flash** (Microsoft small coding model) broadly available across Copilot surfaces 2026-06-18 — added to the cheapest-fast tier. Routed through two expert panels (usefulness → both USEFUL; detailed review → APPROVE with refinements applied); panels concurred. No migration — knowledge-file content only.

## [0.3.6] — 2026-06-17

Freshness-anchor refresh — **xAI Grok Build CLI + `grok-build-0.1` verified and added**. The prior review's Grok Build line was a flagged `[unverified — confirm at docs.x.ai]` placeholder; this sweep verified it across the xAI primary ([x.ai/news/grok-build-cli](https://x.ai/news/grok-build-cli), [x.ai/cli](https://x.ai/cli)) plus 10 secondaries (incl. OpenRouter / Vercel AI Gateway / Requesty, which list `grok-build-0.1` as a deployable model). The vendor doc pages 403 automated `WebFetch`, so values were read via `WebSearch` per the file's 403 route ladder. (Originally cut as 0.3.5; renumbered to 0.3.6 on merge after the 2026-06-13 Fable 5 suspension sweep independently took 0.3.5 on main.)

### Changed

- **`knowledge/cross-tool-model-lineup-2026.md`** — (1) added a **`grok-build-0.1`** row to the Grok table as a **distinct coding-agent SKU** (256K context · $1 in / $2 out · cached $0.20; text+image, tool-calling, structured output, **always-on/non-dialable reasoning**), framed explicitly as sub-flagship-by-design (cheaper + smaller window than Grok 4.3) so the row doesn't read as a transcription error, and noting house opinion #6's reasoning-dial lever does not apply to an always-on model; the row carries retrieval date **2026-06-17** + `[verify-at-use]` on the row itself (satisfies `check-lineup-citations.py`). (2) Replaced the `[unverified]` **Grok Build CLI** bullet with a verified, dated, cited description (beta launched 2026-05-14, expanded 2026-05-25; up to **8 parallel sub-agents in isolated Git worktrees**, native MCP, plan mode, **ACP** support) — `[verify-at-use — beta]` preserved. (3) Updated the AGENT decision-tree leaf to map the coding-agent tier to grok-build-0.1 (with a 1M+-context caveat to the flagship). (4) Re-dated `Last reviewed` → **2026-06-17** (preserving the 2026-06-13 Fable 5 suspension reference from 0.3.5), added the Grok Build sources to the header, and added a 2026-06-17 sweep note.
- Version **0.3.5 → 0.3.6** bumped in `.claude-plugin/plugin.json` **and** the `marketplace.json` catalog entry in lockstep (CI fails on drift).

## [0.3.5] — 2026-06-13

Research-sweep **correction** (Tier-A weekly news sweep; freshness anchor) — **Claude Fable 5 was suspended on 2026-06-12** across the Anthropic API, AWS Bedrock, and all GitHub Copilot surfaces under a US export-control directive (disputed; Anthropic working to restore). This **supersedes the 2026-06-09 Copilot GA** recorded in this file. Verified this session against the primary [Anthropic statement](https://www.anthropic.com/news/fable-mythos-access) (corroborated by Bloomberg + CNBC). Routed through three expert panels (usefulness → USEFUL/unanimous; detailed review → APPROVE-WITH-FIX, fixes applied).

### Fixed

- **`knowledge/cross-tool-model-lineup-2026.md`** — annotated the Copilot coding-agent table row and the Fable 5 bullet as **SUSPENDED 2026-06-12** (was listed GA + selectable); noted the "free through 2026-06-22" inclusion window is suspended-with-access (expiry date unchanged, resumes only if access returns); re-route to **Opus 4.8** as the top Copilot Claude option until restored; added a 2026-06-13 sweep note. Other Claude models in Copilot (Opus 4.8, Sonnet 4.6, Haiku 4.5) unaffected. Framed as fluid/disputed (`[verify-at-use]`), not a deprecation.
- Version **0.3.4 → 0.3.5** in `.claude-plugin/plugin.json` **and** `marketplace.json` (lockstep).

## [0.3.4] — 2026-06-11

Research-sweep re-verify — re-checked the **Microsoft Foundry Fable 5** sub-claim against the authoritative `learn.microsoft.com` Foundry Claude-model table via the **Microsoft-Learn MCP**. Despite the Azure blog and the `ai.azure.com/catalog/models/claude-fable-5` catalog page announcing GA, the Learn **deployable-model table still does not list `claude-fable-5`** (it lists Opus 4-8/4-7/4-6/4-5/4-1, Sonnet 4-6/4-5, Haiku 4-5 previews + the gated `claude-mythos-preview`).

### Changed

- **`knowledge/cross-tool-model-lineup-2026.md`** — **sharpened** the Foundry Fable 5 caveat in the Copilot bullet: the prior wording ("the Foundry Learn model table still lists only the gated `claude-mythos-preview`") was imprecise (the Opus/Sonnet/Haiku families are listed too); restated as "the Learn table lists Opus/Sonnet/Haiku previews + gated `claude-mythos-preview` but does **not** list `claude-fable-5`," with the authoritative Learn URL and a **2026-06-11 re-verify note** added beside the existing sweep note. Caveat **sharpened, not struck** — a vendor blog/catalog announcement is not a deployable-model-table listing.
- Version **0.3.3 → 0.3.4** bumped in `.claude-plugin/plugin.json` **and** the `marketplace.json` catalog entry in lockstep (CI fails on drift).

## [0.3.3] — 2026-06-10

Freshness-anchor follow-up — codified the **403 route ladder** in the lineup's "How to keep this current" (the header already noted the vendor doc pages 403 automated fetch; this says what to *do* about it).

### Changed

- **`knowledge/cross-tool-model-lineup-2026.md`** — added a 403 route-ladder sweep note pointing at [`webfetch-hardening`](../ravenclaude-core/skills/webfetch-hardening/SKILL.md): on a 403, `WebSearch` the page (it reads the bot-blocked content the agent's `WebFetch` can't — how the Copilot/Anthropic primaries were read this sweep) → domain MCP → non-blocked host → secondaries last; Wayback + UA-spoofing unavailable.
- **Softened the Fable 5 Microsoft Foundry claim** in the Copilot bullet: Foundry **announced** (Azure blog), but the Foundry Learn model table still lists only the gated `claude-mythos-preview` as of 2026-06-10 — re-verify.
- Version **0.3.2 → 0.3.3** bumped in `.claude-plugin/plugin.json` **and** the `marketplace.json` catalog entry in lockstep.

## [0.3.2] — 2026-06-10

Freshness-anchor refresh — **Claude Fable 5 is GA in GitHub Copilot** ([Changelog 2026-06-09](https://github.blog/changelog/2026-06-09-claude-fable-5-is-generally-available-for-github-copilot/); retrieved 2026-06-10). Anthropic's first public **Mythos-class** model; the Copilot changelog 403s automated fetch, so facts are cross-referenced across the GitHub/Microsoft posts + dev guides (the doc's accepted "primary 403 → cross-reference" pattern).

### Changed

- **`knowledge/cross-tool-model-lineup-2026.md`** — added **Fable 5 (GA 2026-06-09)** to the Copilot coding-agent verified row (also satisfying the closed-world rule so agents may name it) and a Copilot bullet: plans **Pro+/Max/Business/Enterprise**; surfaces VS Code/Visual Studio/JetBrains/Xcode/Eclipse/Copilot CLI/cloud agent/github.com/mobile; **included free through 2026-06-22** then usage-credit (written as an expiring dated caveat); **Business/Enterprise admins must enable the Fable 5 policy, off by default**; also on AWS Bedrock + Microsoft Foundry; API `claude-fable-5` at **$10/$50 per Mtok (2× Opus 4.8)**. Vendor-framing/single-source claims carry `[verify-at-use — single-source]`. Re-dated `Last reviewed` 2026-06-09 → 2026-06-10 and added a sweep note that Fable 5 was a **same-day-of-last-review miss**. All additions carry a date/citation/`[verify-at-use]` per the `check-lineup-citations.py` gate.
- Version **0.3.1 → 0.3.2** bumped in `.claude-plugin/plugin.json` **and** the `marketplace.json` catalog entry in lockstep (CI fails on drift).

## [0.3.1] — 2026-06-09

Freshness-anchor refresh — **Claude Opus 4.8 is now GA in GitHub Copilot** ([Changelog 2026-05-28](https://github.blog/changelog/2026-05-28-claude-opus-4-8-is-generally-available-for-github-copilot/); retrieved 2026-06-09).

### Changed

- **`knowledge/cross-tool-model-lineup-2026.md`** — added **Opus 4.8 (GA 2026-05-28)** to the Copilot coding-agent + mobile-picker rows; added a Copilot bullet (Pro+/Business/Enterprise; selectable in VS Code all modes + Visual Studio/JetBrains/Xcode/Eclipse/Copilot CLI/GitHub Mobile/Copilot App; launched at a 15× premium-request multiplier that closed when Usage-Based Billing went live 2026-06-01 — re-confirm the current multiplier); re-dated the Copilot row to 2026-06-09 and added the GitHub Changelog citation. Codex/Grok rows unchanged (still within their 2026-05-31 retrieval window). All additions carry a date/citation/`[verify-at-use]` per the `check-lineup-citations.py` gate.



Value-add build-out — completes the scenarios bank, adds two right-sizing-focused Mermaid decision-tree knowledge files (complementing the PR #315 trees), and ships the plugin's first runnable helper: a cost-per-resolved-task calculator with **no baked-in prices**. Honestly dispositions the runtime/MCP/LSP tier as N-A for an advisory knowledge vertical. Every model fact added carries a citation, an ISO retrieval date, or a `[verify-at-use]` marker — and the two new knowledge files pass the `check-lineup-citations.py` gate.

- **Scenarios bank completed** (`scenarios/`) — the README indexed four scenarios but only one file existed; added the three missing dated, scope-tagged engagement scenarios (mirrors the marketplace 9-field schema, `product_version: "n/a"` for an advisory vertical):
  - `2026-06-05-codex-reasoning-level-before-model-upgrade.md` — raise the Codex reasoning dial before a model upgrade for a latency-tolerant hard bug; surfaces the verified-this-date nuance that **on Codex cost is set by the model, not the reasoning level** (higher reasoning costs latency, not dollars).
  - `2026-06-05-grok-code-fast-1-retirement-silent-rebill.md` — the retired `grok-code-fast-1` slug still resolves and silently redirects to Grok 4.3 pricing; the canonical retirement-with-billing-consequence catch.
  - `2026-06-05-hallucinated-model-closed-world-catch.md` — refusing to extrapolate `GPT-5.6` / `Grok 4.5` from version-number cadence; the closed-world rule in action (not in lineup → offer to verify live → re-anchor on a real SKU).
- **2 new Mermaid decision-tree knowledge files** (complement, do not duplicate, the PR #315 trees in `ai-coding-decision-trees.md`):
  - `ai-coding-right-size-cost-decision-tree.md` — the **cost-per-resolved-task** right-sizing tree (the money question the agents asserted but never operationalized), with a tier-relative tradeoff table. Opted into the citation gate.
  - `ai-coding-mode-selection-decision-tree.md` — **interaction-mode** selection (inline completion vs. chat/edit vs. autonomous agent) one step *before* the model question, with a per-vendor surface mapping. Opted into the citation gate.
- **First runnable helper** `scripts/right_size_cost.py` (stdlib only, Python 3.8+, `ruff`-clean) — two modes: `per-task` (rank candidate tiers by cost-per-resolved-task = cost-per-call ÷ resolution-rate) and `mix` (single-pin vs. right-sized-per-shape spend, the "I pinned the top model for everything" anti-pattern made numeric). **No vendor prices are baked in** — every number is user-supplied; the tool does the arithmetic and points back to the dated lineup for figures.

### Honestly N-A for an advisory knowledge vertical (documented, not forced)
Bundled code-aware MCP server, LSP, `bin/`, monitors, output-styles, themes, and `settings.json` tuning are genuinely not applicable to a non-Claude model-selection *advisory* plugin — there is no consumer codebase, runtime, or live model API this plugin operates on. Each is dispositioned with a one-line reason in `CLAUDE.md` § "Value-add completeness (build-out 2026-06-05)". The one runtime item with real advisory value — a calculator — **was** built (`scripts/right_size_cost.py`).

### Shared-file changes required (orchestrator-owned, NOT done here)
- `.repo-layout.json` `allowed_globs` already covers `plugins/*/scenarios/**`, `plugins/*/knowledge/**`, and `plugins/*/scripts/**` — confirmed, no edit needed.
- `.claude-plugin/marketplace.json` `version` must be bumped `0.2.2` → `0.3.0` to match `plugin.json` (CI fails on drift). Not edited here per the build-out's no-marketplace.json-edit constraint — flagged for the orchestrator.

## [0.2.x] — prior releases
3 strategist agents (`copilot-model-strategist`, `codex-model-strategist`, `grok-model-strategist`), 8 skills, 4 templates, a 24-rule best-practices set, and a citation-grounded, dated cross-tool model-lineup knowledge bank with consolidated decision trees (PR #315) — guidance for model selection across GitHub Copilot, OpenAI Codex, and xAI Grok over a single freshness-anchored source of truth.
