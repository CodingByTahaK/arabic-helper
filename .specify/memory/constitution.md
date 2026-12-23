<!--
Sync Impact Report
- Version change: 1.0.0 → 2.0.0 (MAJOR: a principle was removed)
- Removed principles: VIII. Maintainer Writes the Core
- Principles I–VII unchanged
- Templates: no changes needed (.specify/templates do not mention principle VIII)
- Follow-up: references to principle VIII removed from specs/001-arabic-tashkil (plan, tasks,
  data model, research) and from test docstrings
- Follow-up TODOs: none
-->

# Arabic Helper Constitution

## Core Principles

### I. Hardware Agnostic

Everything MUST work on an ordinary CPU. A GPU MAY be used when present but MUST NOT be required.
Code MUST NOT contain machine-specific paths or settings.

### II. Lightweight

The project MUST be one small app. No database or frontend framework unless a feature needs it.
Use the smallest model that is accurate enough. Adding tashkil to one sentence MUST take under
2 seconds on a typical laptop CPU.

### III. Few Dependencies

Keep dependencies few. Every new dependency MUST come with an explanation of why it is needed.

### IV. Editable Output

Generated Arabic text MUST always be editable by the user.

### V. Secrets in .env

Secrets MUST live in `.env` and MUST NOT be committed.

### VI. Tested Core

Core functions MUST have tests.

### VII. One-Command Start

Anyone MUST be able to run the app from a fresh clone by following the README, with one command
to start it.

## Governance

This constitution overrides other practices. Changes are made by editing this file and bumping the
version (MAJOR: remove or redefine a principle; MINOR: add a principle; PATCH: wording only).

**Version**: 2.0.0 | **Ratified**: 2026-12-22 | **Last Amended**: 2026-12-23
