<!--
Sync Impact Report
- Version change: (template) → 1.0.0
- Principles: template placeholders replaced with 8 user-defined principles (I–VIII)
- Added sections: none beyond Core Principles and Governance
- Removed sections: template SECTION_2 and SECTION_3 (user asked for no other rules)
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

### VIII. Maintainer Writes the Core

The maintainer writes the core logic. AI explains, reviews and writes boilerplate.

## Governance

This constitution overrides other practices. Changes are made by editing this file and bumping the
version (MAJOR: remove or redefine a principle; MINOR: add a principle; PATCH: wording only).

**Version**: 1.0.0 | **Ratified**: 2026-12-22 | **Last Amended**: 2026-12-22
