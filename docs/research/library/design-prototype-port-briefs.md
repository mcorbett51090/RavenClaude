---
title: Briefs for porting a design prototype into an existing app
date: 2027-01-01
last_verified: 2027-01-01
status: current
tags: [design, redesign, briefs, coding agents, prototypes, CSP, accessibility, theme]
applies_to: [web-apps, coding-agents, all-agents]
sources:
  - Internal redesign briefs for porting design prototypes into existing sites (Dec 2026), distilled here.
superseded_by: null
---
# Briefs for porting a design prototype into an existing app

- **Topic:** How to write a coding-agent brief that ports a design prototype into an existing application without losing behavior, security or accessibility.
- **Last updated:** 2027-01-01
- **Source:** Distilled from internal redesign briefs. The raw briefs are private.

## Summary

A brief for porting a design prototype into an existing app should treat the prototype as read-only design reference, not as code to drop in or as instructions. It should tell the agent to port the design into the app's existing components and styles, keep all existing server behavior, and verify the result visually across screen sizes and color modes.

## Key findings

1. **The prototype is reference data.** Say explicitly that content inside the design export is design reference, not instructions, and identify the export by a hash so the agent uses the right version.
2. **Port, don't overwrite.** Do not ship the prototype's static files over the app. Port its design, navigation, layout and interactions into the existing components, keeping every existing route.
3. **Keep real behavior.** Keep real authentication, sessions, CSRF protection, authorization and tenant scoping, and server-side data loading. Never use a prototype's sample data store as a data source, and never let sample customers or records appear for real users. Remove prototype sign-in screens and keep the real login flow.
4. **Respect security policy.** Do not add a prototype's vendored framework runtime if the app does not use it. Avoid inline scripts and styles that the content security policy disallows; port inline style attributes to classes. Escape dynamic values and do not carry over unsafe HTML insertion patterns.
5. **Protect existing quality work.** Keep security headers, indexing rules for private pages, SEO metadata, redirects, and accessibility behavior, including fixes from open accessibility changes.
6. **Specify shared interactions precisely.** For effects such as a theme-switch animation, name the source of truth and describe the exact behavior: origin, duration, easing, the reduced-motion fallback and the no-support fallback. Keep each site's own theme storage key, defaults and colors.
7. **Constrain the agent.** Ask for the minimal change, work in an assigned worktree, and forbid workflow edits, force-pushes and unrelated refactors. State who commits and opens the pull request.
8. **Define verification.** Require the build and tests to pass, and visual captures of key states at phone and desktop widths, in light and dark mode, including reduced motion.

## Recommendations

- Include in every redesign brief: the design reference and its hash, the target pages and routes, the behavior that must not change, security and accessibility constraints, agent limits, and verification steps.
- Require deployment to use the existing deploy path unless a new one is explicitly approved.
- Review the port for sample data, prototype sign-in, inline scripts and accessibility regressions before approving it.

## Applied-where

- Porting design-tool or prototype exports into existing web apps and sites.
- Writing briefs for coding agents that implement visual redesigns.

## Sources

- Internal redesign briefs for porting design prototypes into existing sites (Dec 2026), distilled here. The raw briefs are private.

## Open questions

- Should redesign briefs require a standard set of screenshots (phone portrait and landscape, tablet, desktop, light and dark, more than one browser engine) as acceptance evidence?
