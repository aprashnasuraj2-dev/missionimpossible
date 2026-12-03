#!/usr/bin/env python3
"""Host-JVM regression for USIM AKA response parsing in pinned EapAkaService.kt."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile

SOURCE_BLOB = "2a8790fcf4c704e73c199d4cfb188108eea318f0"
SUCCESS_MARKER = "                // RFC 4187 7: MK is keyed on the identity the peer announced (the EAP_ID sent to the server)"
SUCCESS_GUARD = "                if (res.size !in 4..16 || ck.size != 16 || ik.size != 16) return null\n\n"
SYNC_MARKER = "                val responsePacket = buildEapAkaSyncFailure(eapId, auts)"
SYNC_GUARD = "                if (auts.size != 14) return null\n\n"

STUBS = {
    "Build.kt": """package android.os
object Build { object VERSION_CODES { const val N = 24 } }
""",
    "TelephonyManager.kt": """package android.telephony
@Suppress("UNUSED_PARAMETER")
class TelephonyManager(private val response: String?) {
    var calls = 0
        private set
    fun getIccAuthentication(app: Int, auth: Int, challenge: String): String? { calls++; return response }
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
    val K_AUT = ByteArray(16) { 0x42.toByte() }
    fun deriveKeys(identity: ByteArray, ik: ByteArray, ck: ByteArray): Map<String, ByteArray> =
        mapOf("K_aut" to K_AUT)
}
""",
    "Probe.kt": """import android.telephony.TelephonyManager
import org.microg.gms.constellation.core.verification.ts43.EapAkaService
import org.microg.gms.constellation.core.verification.ts43.Fips186Prf
import javax.crypto.Mac
import javax.crypto.spec.SecretKeySpec

private fun attr(type: Int, data: ByteArray): ByteArray = ByteArray(20).apply {
    this[0] = type.toByte()
    this[1] = 5
    System.arraycopy(data, 0, this, 4, minOf(16, data.size))
}
private fun challenge(): ByteArray {
    val rand = attr(1, ByteArray(16) { 1 })
    val autn = attr(2, ByteArray(16) { 2 })
    val macAttr = attr(11, ByteArray(16))
    val size = 8 + rand.size + autn.size + macAttr.size
    val packet = byteArrayOf(1, 7, (size shr 8).toByte(), size.toByte(), 23, 1, 0, 0) + rand + autn + macAttr
    val mac = Mac.getInstance("HmacSHA1").apply {
        init(SecretKeySpec(Fips186Prf.K_AUT, "HmacSHA1"))
    }.doFinal(packet)
    System.arraycopy(mac, 0, packet, 8 + 20 + 20 + 4, 16)
    return packet
}
private fun success(resLen: Int = 8, ckLen: Int = 16, ikLen: Int = 16, tail: ByteArray = byteArrayOf()): ByteArray =
    byteArrayOf(0xDB.toByte(), resLen.toByte()) + ByteArray(resLen) { 3 } +
        byteArrayOf(ckLen.toByte()) + ByteArray(ckLen) { 4 } +
        byteArrayOf(ikLen.toByte()) + ByteArray(ikLen) { 5 } + tail
private fun sync(autsLen: Int): ByteArray =
    byteArrayOf(0xDC.toByte(), autsLen.toByte()) + ByteArray(autsLen) { 6 }
private data class Case(val name: String, val response: ByteArray, val expectedNonNull: Boolean)

fun main() {
    val validKc = byteArrayOf(8) + ByteArray(8) { 7 }
    val cases = listOf(
        Case("success_valid_res4", success(resLen = 4), true),
        Case("success_valid_res16", success(resLen = 16), true),
        Case("success_res0", success(resLen = 0), false),
        Case("success_res3", success(resLen = 3), false),
        Case("success_res17", success(resLen = 17), false),
        Case("success_ck15", success(ckLen = 15), false),
        Case("success_ck17", success(ckLen = 17), false),
        Case("success_ik15", success(ikLen = 15), false),
        Case("success_ik17", success(ikLen = 17), false),
        Case("success_optional_kc", success(tail = validKc), true),
        Case("sync_valid_auts14", sync(14), true),
        Case("sync_auts0", sync(0), false),
        Case("sync_auts13", sync(13), false),
        Case("sync_auts15", sync(15), false),
        Case("unknown_tag", byteArrayOf(0xDD.toByte()), false)
    )
    val request = java.util.Base64.getEncoder().encodeToString(challenge())
    var failures = 0
    for (case in cases) {
        val tm = TelephonyManager(java.util.Base64.getEncoder().encodeToString(case.response))
        val result = EapAkaService(tm).performSimAkaAuth(request, "synthetic.invalid")
        val actual = result != null
        val passed = actual == case.expectedNonNull
        if (!passed) failures++
        println(case.name + ": expectedNonNull=" + case.expectedNonNull + " actualNonNull=" + actual +
            " telephonyCalls=" + tm.calls + " pass=" + passed)
    }
    println("failures=" + failures + "/" + cases.size)
    if (failures != 0) kotlin.system.exitProcess(1)
}
""",
}


def git_blob(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def patched(source: str) -> str:
    if source.count(SUCCESS_MARKER) != 1 or source.count(SYNC_MARKER) != 1:
        raise ValueError("guard insertion marker mismatch")
    source = source.replace(SUCCESS_MARKER, SUCCESS_GUARD + SUCCESS_MARKER, 1)
    return source.replace(SYNC_MARKER, SYNC_GUARD + SYNC_MARKER, 1)


def run_variant(root: Path, name: str, source: str) -> tuple[int, set[str]]:
    variant = root / name
    variant.mkdir()
    (variant / "EapAkaService.kt").write_text(source, encoding="utf-8")
    for filename, contents in STUBS.items():
        (variant / filename).write_text(contents, encoding="utf-8")
    jar = variant / "probe.jar"
    compile_result = subprocess.run(
        ["kotlinc", *map(str, sorted(variant.glob("*.kt"))), "-include-runtime", "-d", str(jar)],
        text=True, capture_output=True, timeout=120,
    )
    if compile_result.returncode != 0:
        print(f"[{name}] compile_exit={compile_result.returncode}")
        print(compile_result.stdout, end="")
        print(compile_result.stderr, end="")
        return 125, {"__compile_failure__"}
    result = subprocess.run(["java", "-jar", str(jar)], text=True, capture_output=True, timeout=15)
    print(f"[{name}] exit={result.returncode}\n{result.stdout}", end="")
    if result.stderr:
        print(result.stderr, end="")
    failures = {
        line.split(":", 1)[0]
        for line in result.stdout.splitlines()
        if line.endswith("pass=false")
    }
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
    print(f"verified source blob={observed}", flush=True)

    expected_failures = {
        "success_res0", "success_res3", "success_res17",
        "success_ck15", "success_ck17", "success_ik15", "success_ik17",
        "sync_auts0", "sync_auts13", "sync_auts15",
    }
    with tempfile.TemporaryDirectory(prefix="rcs-sim-response-") as temp:
        root = Path(temp)
        baseline = run_variant(root, "baseline", source)
        guarded = run_variant(root, "guarded", patched(source))
    if baseline != (1, expected_failures) or guarded != (0, set()):
        print(f"unexpected baseline={baseline!r} guarded={guarded!r}")
        return 1
    print("Verified semantic USIM response-length defects and temporary guards on host JVM only")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
