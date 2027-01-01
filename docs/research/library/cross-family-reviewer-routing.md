---
title: Cross-family reviewer routing for agent-authored pull requests
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [code-review, cross-model, reviewer routing, authorship, identity, factory]
applies_to: [review-automation, all-agents]
sources:
  - Internal design notes for routing reviews between model families (Dec 2026 - Jan 2027), distilled here.
superseded_by: null
---
# Cross-family reviewer routing for agent-authored pull requests

- **Topic:** How to route code review so that a pull request is reviewed by a different model family than the one that wrote it, and how to verify who wrote and who reviewed.
- **Last updated:** 2027-01-01
- **Source:** Distilled from internal review-routing designs and stall diagnoses. Private details stay in the private operations notes.

## Summary

Cross-family reviewer routing sends pull requests written by one model family to a reviewer from another family, because models tend to miss the kinds of bugs their own family introduces. Routing only works if authorship and reviewer identity are established from verified evidence, such as the app that posted a comment, rather than from names, branch prefixes or relayed text.

## Key findings

1. **Route by author family.** Pull requests authored by one family go first to a reviewer from a different family, and the reverse. The evidence behind this is described in the library entry on risk-tiered code review (proposed separately).
2. **Verify the reviewer's posting identity.** A verdict from an external reviewer lane should count only when it was posted through that reviewer's verified app identity. A relay posted by a person or a personal token on the reviewer's behalf is not proof of who reviewed, and should be refused for counting.
3. **Preserve identity metadata end to end.** Comment normalizers and relays can drop the field that records which app posted a comment. If they do, a genuine review looks like a relay and is refused, or a relay looks genuine. Every component that reads comments must keep that field.
4. **Bind verdicts to the exact head.** A counting verdict names the full head commit in its marker and verdict line, and answers a review request for that same head.
5. **Authorship evidence must be trustworthy.** Branch prefixes are not authorship evidence. Credits such as co-author lines can rule a reviewer family out, but should not by themselves establish authorship. Failed attempts that produced no commit should not count as contributions.
6. **Unknown authorship must fail in a defined way.** When the author family cannot be determined, the pipeline needs an explicit rule, and the status must say that the reviewer was refused because the author family is unknown, not a generic "no review request" message.
7. **Avoid depending on scarce reviewers.** Routing should fall through to the next eligible cross-family reviewer when the first is out, and premium reviewer lanes should be a last resort controlled by a runtime switch.

## Recommendations

- Record the author family from verified sources when the pull request is built, so later routing does not have to infer it.
- Accept external-lane verdicts only from the verified app identity, bound to the exact head and to a review request at that head.
- Add tests that a relayed verdict, a verdict at an old head, and a verdict from the author's own family are all refused, and that identity metadata survives every normalizer.
- Report the real refusal reason in status text.
- Keep the reviewer order and last-resort switches as runtime settings.

## Applied-where

- Review automation where agents from different model families both write and review code.
- Any pipeline that counts review verdicts posted as comments by bots or apps.

## Sources

- Internal design notes for routing reviews between model families (Dec 2026 - Jan 2027), distilled here. The raw notes are private.
- Related topic: risk-tiered code review for AI-authored pull requests (library entry proposed separately).

## Open questions

- Should a verified app identity be enough to establish the author family of a pull request opened by an agent, without any trailer?
