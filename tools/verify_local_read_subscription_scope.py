#!/usr/bin/env python3
"""Deterministic state model for Constellation local-read subscription scoping.

This is deliberately classified as a synthetic state model, not Android runtime
execution. It fingerprints the exact loadLocalVerifications() function from an
inspected RCS contribution, then demonstrates the behavioral consequence of the
function not consulting the currently active/readable SIM set.
"""
from __future__ import annotations

import argparse
import hashlib
from dataclasses import dataclass
from pathlib import Path

SOURCE_BLOB = "615e5348c5840b2fef0d387d1bc8b7cf19ebf762"
FUNCTION_SHA256 = "e7f8c026e08226472cd68471f4ec29727c686857890f8223cddc00dbe474a03e"
START = "private fun loadLocalVerifications("
END = "/** Mirrors the shape the read-only RPC path returns for a verified number. */"


@dataclass(frozen=True)
class Case:
    name: str
    stored: tuple[str, ...]
    targeted: tuple[str, ...]
    active: tuple[str, ...]
    expected_current: tuple[str, ...] | None
    expected_scoped: tuple[str, ...] | None


def git_blob(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def extract_function(source: str) -> str:
    start = source.find(START)
    end = source.find(END, start)
    if start < 0 or end < 0:
        raise ValueError("loadLocalVerifications source markers were not found")
    return source[start:end]


def current_model(stored: tuple[str, ...], targeted: tuple[str, ...]) -> tuple[str, ...] | None:
    """Mirror only the IMSI-selection semantics of the exact production function."""
    if not stored:
        return None
    if any(not imsi for imsi in targeted):
        return None
    requested = tuple(dict.fromkeys(targeted))
    if not requested:
        return stored
    by_imsi = set(stored)
    if any(imsi not in by_imsi for imsi in requested):
        return None
    return requested


def active_scoped_model(
    stored: tuple[str, ...],
    targeted: tuple[str, ...],
    active: tuple[str, ...],
) -> tuple[str, ...] | None:
    """Fail closed for stale targeted IMSIs and never serve removed-SIM cache entries."""
    if not stored:
        return None
    if any(not imsi for imsi in targeted):
        return None
    active_set = set(active)
    requested = tuple(dict.fromkeys(targeted))
    if requested:
        if any(imsi not in active_set for imsi in requested):
            return None
        by_imsi = set(stored)
        if any(imsi not in by_imsi for imsi in requested):
            return None
        return requested

    matching = tuple(imsi for imsi in stored if imsi in active_set)
    return matching or None


CASES = (
    Case("target_active_cached", ("A",), ("A",), ("A",), ("A",), ("A",)),
    Case("target_removed_cached", ("A",), ("A",), ("B",), ("A",), None),
    Case("target_no_active_sim", ("A",), ("A",), (), ("A",), None),
    Case("target_missing_cache", ("A",), ("B",), ("B",), None, None),
    Case("untargeted_all_active", ("A", "B"), (), ("A", "B"), ("A", "B"), ("A", "B")),
    Case("untargeted_one_removed", ("A", "B"), (), ("B",), ("A", "B"), ("B",)),
    Case("untargeted_all_removed", ("A", "B"), (), ("C",), ("A", "B"), None),
    Case("incomplete_target_descriptor", ("A",), ("",), ("A",), None, None),
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()

    data = args.source.read_bytes()
    observed_blob = git_blob(data)
    if observed_blob != SOURCE_BLOB:
        parser.error(f"source blob mismatch: expected {SOURCE_BLOB}, got {observed_blob}")

    function = extract_function(data.decode("utf-8"))
    observed_function_sha = hashlib.sha256(function.encode()).hexdigest()
    if observed_function_sha != FUNCTION_SHA256:
        parser.error(
            "loadLocalVerifications fingerprint mismatch: "
            f"expected {FUNCTION_SHA256}, got {observed_function_sha}"
        )
    if "buildImsiToSubscriptionInfoMap" in function or "active" in function.lower():
        parser.error("source now appears to consult active subscriptions; re-audit the model")

    failures = 0
    deltas = 0
    print(f"verified source blob={observed_blob}")
    print(f"verified function sha256={observed_function_sha}")
    for case in CASES:
        current = current_model(case.stored, case.targeted)
        scoped = active_scoped_model(case.stored, case.targeted, case.active)
        passed = current == case.expected_current and scoped == case.expected_scoped
        if not passed:
            failures += 1
        if current != scoped:
            deltas += 1
        print(
            f"{case.name}: current={current} scoped={scoped} "
            f"expectedCurrent={case.expected_current} expectedScoped={case.expected_scoped} "
            f"delta={current != scoped} pass={passed}"
        )

    print(f"model_failures={failures}/{len(CASES)}")
    print(f"subscription_scope_deltas={deltas}/{len(CASES)}")
    if failures:
        return 1
    if deltas != 4:
        print(f"unexpected delta count: expected 4, got {deltas}")
        return 1
    print(
        "Verified state-model counterexample: exact local-read selection can serve cached "
        "records for IMSIs that are no longer in the supplied active-SIM set"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
