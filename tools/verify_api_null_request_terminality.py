#!/usr/bin/env python3
"""Verify null-request terminality at pinned Constellation/Asterism Binder entrypoints.

This is a source-structure regression, not Android Binder runtime execution. It
fingerprints exact source blobs and proves that a non-null callback paired with
a null request/bundle takes a silent-return branch at seven API entrypoints.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

ASTERISM_BLOB = "be7d43675f61f88bb3e42d7b64ccdaca28fea15d"
CONSTELLATION_BLOB = "9eae6213a4f3a192b2b1daa30b79143181a1c361"

CASES = (
    ("asterism", "getAsterismConsent", "if (cb == null || request == null) return"),
    ("asterism", "setAsterismConsent", "if (cb == null || request == null) return"),
    ("constellation", "verifyPhoneNumberV1", "if (cb == null || bundle == null) return"),
    ("constellation", "verifyPhoneNumberSingleUse", "if (cb == null || bundle == null) return"),
    ("constellation", "verifyPhoneNumber", "if (cb == null || request == null) return"),
    ("constellation", "getIidToken", "if (cb == null || request == null) return"),
    ("constellation", "getPnvCapabilities", "if (cb == null || request == null) return"),
)


def git_blob(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def method_block(source: str, name: str) -> str:
    marker = f"override fun {name}("
    start = source.find(marker)
    if start < 0:
        raise ValueError(f"method not found: {name}")
    next_override = source.find("\n    override fun ", start + len(marker))
    end = next_override if next_override >= 0 else source.find("\n}", start)
    if end < 0:
        raise ValueError(f"method end not found: {name}")
    return source[start:end]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asterism_source", type=Path)
    parser.add_argument("constellation_source", type=Path)
    args = parser.parse_args()

    sources = {}
    for key, path, expected_blob in (
        ("asterism", args.asterism_source, ASTERISM_BLOB),
        ("constellation", args.constellation_source, CONSTELLATION_BLOB),
    ):
        data = path.read_bytes()
        observed = git_blob(data)
        if observed != expected_blob:
            parser.error(f"{key} source blob mismatch: expected {expected_blob}, got {observed}")
        sources[key] = data.decode("utf-8")
        print(f"verified {key} source blob={observed}")

    failures = 0
    silent = 0
    for family, name, guard in CASES:
        block = method_block(sources[family], name)
        has_guard = guard in block
        has_dispatch_before_guard = block.find("dispatch(") >= 0 and block.find("dispatch(") < block.find(guard)
        # If callback is non-null and request is null, this exact guard returns before dispatch or
        # any method-specific error callback. The state model therefore has no terminal delivery.
        terminal_for_nonnull_callback_null_request = not has_guard or has_dispatch_before_guard
        passed = has_guard and not has_dispatch_before_guard and not terminal_for_nonnull_callback_null_request
        if not passed:
            failures += 1
        if has_guard and not has_dispatch_before_guard:
            silent += 1
        print(
            f"{family}.{name}: silentNullRequestReturn={has_guard and not has_dispatch_before_guard} "
            f"terminalCallbackForNonnullCbNullRequest={terminal_for_nonnull_callback_null_request} "
            f"pass={passed}"
        )

    print(f"silent_null_request_entrypoints={silent}/{len(CASES)}")
    # Success here means the diagnostic reproduced the expected residual behavior.
    if failures:
        return 1
    if silent != len(CASES):
        return 1
    print(
        "Verified source-level terminality gap: seven Binder entrypoints silently return "
        "when a callback exists but the request/bundle is null"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
