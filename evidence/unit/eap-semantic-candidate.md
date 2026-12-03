# EAP-AKA USIM semantic-length candidate — exact-source fail-before/pass-after

Date: 2026-12-01

## Source under test

- GmsCore contribution: `djamelghorab/GmsCore@18a4c216b0b3178006727e16f8ac34e5ecc51aa4`
- Production path: `play-services-constellation/core/src/main/kotlin/org/microg/gms/constellation/core/verification/ts43/EapAkaService.kt`
- Verified production Git blob: `2a8790fcf4c704e73c199d4cfb188108eea318f0`
- Control branch: `session/rcs-engineering analysis-002`
- Candidate workflow head: `abb3ff0c305db88ccf87be73a09c22b558034529`

## Clean GitHub Actions result

- Workflow: `RCS EAP candidate regression`
- Run ID: `46649700288`
- Job ID: `142650263104`
- Run URL: https://github.com/aprashnasuraj2-dev/missionimpossible/actions/runs/46649700288
- Conclusion: **success**
- Artifact ID: `15490077220`
- Artifact: `rcs-eap-candidate-regression`
- Artifact digest: `sha256:71a0919d3da5ce84670153c771229acaa5c26f25a1f867a16e7bd3477e930682`
- Artifact expiry: 2027-03-01T12:47:46Z

The workflow first ran the existing `EapAkaServiceTest` as a preflight and required it to succeed. It then ran the new semantic-length fixture on the exact unmodified source and required an actual JUnit XML test failure; an infrastructure/build failure would fail the workflow rather than count as a regression.

## Baseline result

Command target:
`org.microg.gms.constellation.core.verification.ts43.EapAkaSemanticLengthsTest`

- Gradle exit: `1`.
- JUnit: **4 test methods, 2 failed**.
- Failed methods:
  - `rejectsSyncFailureResponsesWithInvalidAutsLengths`
  - `rejectsSuccessResponsesWithOutOfRangeResLengths`
- Passing counterexample method: `preservesValidBoundaryResponses`.
- `rejectsSuccessResponsesWithInvalidCkOrIkLength` already passed on the exact source because malformed CK/IK ultimately cause the existing challenge-MAC path to return null. The candidate's CK/IK size checks therefore move rejection earlier to the USIM response boundary; they are not a newly observable null-vs-non-null behavior in this real-source fixture.

Baseline hashes:
- preflight log: `caadb6f272daf965782416c3de11dd5a9eee517aef0082b9818e37755f444490`
- baseline log: `57767782dbc7f65f8a3f5c26bd7c2e73fb8eed1e1b097a30dbe7cc9c83cafbd6`
- targeted JUnit XML: `506f55b8cbc87c77c530fcc9df771fb8309ca502119ac617f19fc1d51569dba7`

## Candidate result

The experimental patch adds semantic checks before response construction/key use:

- RES length: 4..16 bytes.
- CK length: 16 bytes.
- IK length: 16 bytes.
- AUTS length: 14 bytes.

The same semantic fixture plus the existing `EapAkaServiceTest` then completed with:

- candidate exit: `0`;
- Gradle: **BUILD SUCCESSFUL**;
- no production ABI/AIDL/state change.

Candidate hashes:
- fixture: `8f49188884e3bf14c8d36b9d0b01a1d0f1467c3cee3550af8a70584c9fa811a3`
- patch: `d3f1927855e43f6568b6326c77c17bacdd7f6a0d08ffb108a34dd9fd09e5fefe`
- candidate log: `19789a51e2bc01b3bb789a5d6813ee276b92c7225230f001644cddd2bd2b7709`
- applied diff: `0c4ac707751c93019be5a04aa628a46233f1e0d4c74e73c3e89a45de002e99f6`

## Invalidated earlier run

Run `46649375849` is **not** evidence of fail-before behavior. Its baseline exit 1 came from Maven Central HTTP 429 while downloading a Robolectric dependency, and the later diff step assumed a Git worktree although the source was a tarball. the audit explicitly discarded that result and strengthened the workflow before rerunning.

## Scope boundary

This establishes a production-source unit-level boundary correction on Robolectric. It does **not** establish live SIM behavior, carrier interoperability, first-activation recovery, end-to-end RCS, issue #2994 resolution, or acceptance status.
