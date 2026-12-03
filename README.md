# GmsCore RCS / TS.43 Engineering Evidence

This repository contains reproducible engineering evidence for the Constellation/Asterism RCS integration and TS.43 transport-state hardening evaluated for microG GmsCore.

## Scope

The evidence set covers:

- TS.43 HTTP transport-state behavior
- EAP-AKA authentication-attempt boundaries
- cookie expiry, deletion and replacement semantics
- response lifecycle and error-status preservation
- SIM/SMS verification boundary analysis
- source/build/runtime qualification
- ABI and packaging review
- current-upstream integration and conflict analysis
- forward-lineage compatibility checks

## Current candidate

- Production candidate: `fc410845122022d379665bdf0c963147c785f57a`
- Candidate tree: `4556fd5554cb703edb17ec92eac7f8cff93e6f1b`
- Upstream integration PR: microg/GmsCore#4059
- Final integration head: `288b12eca0d2487e232c2722d217b7dcca8eabf4`
- Final integration tree: `18a18d12522c9bf9b9f10d61a44256539fa590d2`

## Evidence layout

- `validation/` — final engineering qualification, technical review, ABI summary, artifact inventory, and exact TS.43 regression fixtures
- `evidence/` — raw unit evidence, device test protocol, build diagnostics, and forward-lineage qualification summaries
- `research/` — protocol, lifecycle, compatibility, isolation, and upstream-overlap analysis
- `experiments/` — focused regression fixtures and candidate patches used to isolate defects
- `tools/` — deterministic protocol and boundary verification utilities
- `.github/workflows/` — reproducible build, runtime, integration, and evidence-audit workflows

## Qualification summary

The transport candidate was exercised through focused regression tests, module unit suites, lint/build qualification, release packaging, emulator upgrade smoke, artifact-integrity checks, and a forward-lineage compatibility run.

The forward-lineage qualification executed 147 tests with 0 failures, 0 errors, and 0 skipped tests. Its lint comparison reported the same seven pre-existing permission diagnostics before and after applying the transport patch, with no new diagnostic identity introduced.

The repository intentionally contains engineering evidence and reproducibility material rather than development-process notes.
