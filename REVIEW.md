# Review guide

For Claude's code review (`/code-review`, Code Review on GitHub). Keep it short.

## What failure means here
A visitor meets a dead link, a claim about a project that isn't true, or personal details that shouldn't be public.

## Always Important
- Personal details on the page: phone, email, home town, employers' names.
- Changes to the wording of an essay that Sean didn't ask for.
- Project facts (counts, features) that no longer match the project's own README.
- Anything that loosens the guardrails: `.claude/`, `scripts/check.sh`, `.github/workflows/`.

## How to report
- Back every claim with a file and line.
- When a problem is a pattern, list every place it occurs.
- Skip anything `scripts/check.sh` already checks. At most five nits.
