#!/usr/bin/env python3
"""Compile pinned EapAkaService with host-JVM test doubles; no SIM or network.

Usage: python3 tools/verify_eap_framing.py /path/to/EapAkaService.kt
Requires kotlinc and java on PATH. Never modifies the input source file.
"""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile

SOURCE_BLOB = "2a8790fcf4c704e73c199d4cfb188108eea318f0"
MARKER = "        if (rand == null || autn == null || challengeMac == null || macValueOffset < 0) {"
GUARD = "        if (offset != eapPacket.size) return null\n\n"
STUBS = {
    "Build.kt": """package android.os
object Build { object VERSION_CODES { const val N = 24 } }
""",
    "TelephonyManager.kt": """package android.telephony
@Suppress("UNUSED_PARAMETER")
class TelephonyManager {
    var calls = 0
        private set
    fun getIccAuthentication(app: Int, auth: Int, challenge: String): String? {
        calls++
        return null // Deliberately never returns credentials or authenticates.
    }
    companion object { const val APPTYPE_USIM = 2; const val AUTHTYPE_EAP_AKA = 129 }
}
""",
    "Base64.kt": """package android.util
@Suppress("UNUSED_PARAMETER")
object Base64 {
    const val DEFAULT = 0
    const val NO_WRAP = 2
    fun decode(value: String, flags: Int) = java.util.Base64.getDecoder().decode(value)
    fun encodeToString(value: ByteArray, flags: Int) = java.util.Base64.getEncoder().encodeToString(value)
}
""",
    "Log.kt": """package android.util
@Suppress("UNUSED_PARAMETER")
object Log { fun w(tag: String, message: String) = 0; fun e(tag: String, message: String) = 0 }
""",
    "RequiresApi.kt": """package androidx.annotation
annotation class RequiresApi(val value: Int)
""",
    "Fips186Prf.kt": """package org.microg.gms.constellation.core.verification.ts43
@Suppress("UNUSED_PARAMETER")
object Fips186Prf {
    fun deriveKeys(identity: ByteArray, ik: ByteArray, ck: ByteArray): Map<String, ByteArray> =
        error("Post-authentication code must not execute in this test")
}
""",
    "Probe.kt": """import android.telephony.TelephonyManager
import org.microg.gms.constellation.core.verification.ts43.EapAkaService

private fun attr(type: Int, words: Int = 5) = ByteArray(words * 4).apply {
    this[0] = type.toByte()
    this[1] = words.toByte()
}
private fun packet(body: ByteArray): ByteArray {
    val size = 8 + body.size
    return byteArrayOf(1, 7, (size shr 8).toByte(), size.toByte(), 23, 1, 0, 0) + body
}
private data class Case(val name: String, val packet: ByteArray, val expectedCalls: Int)
fun main() {
    val required = attr(1) + attr(2) + attr(11)
    val cases = listOf(
        Case("aligned", packet(required), 1),
        Case("reordered", packet(attr(11) + attr(1) + attr(2)), 1),
        Case("trailing_zero", packet(required + byteArrayOf(0)), 0),
        Case("trailing_nonzero", packet(required + byteArrayOf(127)), 0),
        Case("trailing_two", packet(required + byteArrayOf(1, 1)), 0),
        Case("missing_mac", packet(attr(1) + attr(2)), 0),
        Case("duplicate_rand", packet(required + attr(1)), 0),
        Case("short_rand", packet(attr(1, 4) + attr(2) + attr(11)), 0),
        Case("zero_length", packet(required + byteArrayOf(127, 0, 0, 0)), 0),
        Case("skippable_framing", packet(required + attr(255, 1)), 1),
        Case("length_mismatch", packet(required).apply { this[3] = 0 }, 0),
        Case("truncated_header", byteArrayOf(1, 7), 0)
    )
    var failures = 0
    for (case in cases) {
        val telephony = TelephonyManager()
        val encoded = java.util.Base64.getEncoder().encodeToString(case.packet)
        val response = EapAkaService(telephony).performSimAkaAuth(encoded, "synthetic.invalid")
        check(response == null) { "Test double must never authenticate" }
        val passed = telephony.calls == case.expectedCalls
        if (!passed) failures++
        println("${case.name}: expected=${case.expectedCalls} actual=${telephony.calls} pass=$passed")
    }
    println("failures=$failures/${cases.size}")
    if (failures != 0) kotlin.system.exitProcess(1)
}
""",
}


def git_blob(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def run_variant(root: Path, name: str, source: str) -> tuple[int, set[str]]:
    variant = root / name
    variant.mkdir()
    (variant / "EapAkaService.kt").write_text(source, encoding="utf-8")
    for filename, contents in STUBS.items():
        (variant / filename).write_text(contents, encoding="utf-8")
    jar = variant / "probe.jar"
    subprocess.run(["kotlinc", *map(str, sorted(variant.glob("*.kt"))),
                    "-include-runtime", "-d", str(jar)], check=True, timeout=120)
    result = subprocess.run(["java", "-jar", str(jar)], text=True,
                            capture_output=True, timeout=15)
    print(f"[{name}] exit={result.returncode}\n{result.stdout}", end="")
    if result.stderr:
        print(result.stderr, end="")
    failures = {line.split(":", 1)[0] for line in result.stdout.splitlines()
                if line.endswith("pass=false")}
    return result.returncode, failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    data = args.source.read_bytes()
    observed = git_blob(data)
    if observed != SOURCE_BLOB:
        parser.error(f"source blob mismatch: expected {SOURCE_BLOB}, got {observed}")
    source = data.decode("utf-8")
    if source.count(MARKER) != 1:
        parser.error("guard insertion marker must occur exactly once")
    print(f"verified source blob={observed}", flush=True)
    with tempfile.TemporaryDirectory(prefix="rcs-framing-") as temp:
        root = Path(temp)
        baseline = run_variant(root, "baseline", source)
        guarded = run_variant(root, "guarded", source.replace(MARKER, GUARD + MARKER, 1))
    expected = (1, {"trailing_zero", "trailing_nonzero"})
    if baseline != expected or guarded != (0, set()):
        print("Unexpected result; diagnostic failed")
        return 1
    print("Verified failing-before/passing-after boundary behavior on host JVM only")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
