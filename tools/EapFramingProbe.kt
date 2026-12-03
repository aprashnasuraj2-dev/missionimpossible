// Offline diagnostic only. No SIM, Android, authentication or network operations.
// Parser control flow transcribed from EapAkaService.kt at #3851/#3976
// blob 2a8790fcf4c704e73c199d4cfb188108eea318f0; not a production patch.
private fun passesFraming(packet: ByteArray, requireExactEnd: Boolean): Boolean {
    if (packet.size < 12) return false
    val declaredLength = ((packet[2].toInt() and 0xFF) shl 8) or
        (packet[3].toInt() and 0xFF)
    if (declaredLength != packet.size) return false
    if (packet[0].toInt() != 1 || packet[4].toInt() != 23 || packet[5].toInt() != 1) return false

    var rand = false
    var autn = false
    var mac = false
    var offset = 8
    while (offset + 2 <= packet.size) {
        val type = packet[offset].toInt() and 0xFF
        val length = (packet[offset + 1].toInt() and 0xFF) * 4
        if (offset + length > packet.size || length < 4) return false
        when (type) {
            1 -> { if (length != 20 || rand) return false; rand = true }
            2 -> { if (length != 20 || autn) return false; autn = true }
            11 -> { if (length != 20 || mac) return false; mac = true }
        }
        offset += length
    }
    // Candidate guard. Does not validate attribute semantics or MAC authenticity.
    if (requireExactEnd && offset != packet.size) return false
    return rand && autn && mac
}

private fun attr(type: Int, words: Int = 5): ByteArray =
    ByteArray(words * 4).apply { this[0] = type.toByte(); this[1] = words.toByte() }

private fun packet(body: ByteArray): ByteArray {
    val size = 8 + body.size
    require(size <= 65535)
    return byteArrayOf(1, 7, (size shr 8).toByte(), size.toByte(), 23, 1, 0, 0) + body
}

private data class Case(val name: String, val bytes: ByteArray, val baseline: Boolean, val guarded: Boolean)

fun main() {
    val required = attr(1) + attr(2) + attr(11)
    val cases = listOf(
        Case("complete required attributes", packet(required), true, true),
        Case("reordered required attributes", packet(attr(11) + attr(1) + attr(2)), true, true),
        Case("one trailing octet", packet(required + byteArrayOf(0)), true, false),
        Case("nonzero trailing octet", packet(required + byteArrayOf(127)), true, false),
        Case("two trailing octets", packet(required + byteArrayOf(1, 1)), false, false),
        Case("missing MAC", packet(attr(1) + attr(2)), false, false),
        Case("duplicate RAND", packet(required + attr(1)), false, false),
        Case("invalid RAND length", packet(attr(1, 4) + attr(2) + attr(11)), false, false),
        Case("zero attribute length", packet(required + byteArrayOf(127, 0, 0, 0)), false, false),
        Case("unknown skippable framing", packet(required + attr(255, 1)), true, true),
        Case("unknown mandatory framing only", packet(required + attr(127, 1)), true, true),
        Case("declared length mismatch", packet(required).apply { this[3] = 0 }, false, false),
        Case("truncated header", byteArrayOf(1, 7), false, false)
    )
    for (case in cases) {
        val baseline = passesFraming(case.bytes, false)
        val guarded = passesFraming(case.bytes, true)
        check(baseline == case.baseline && guarded == case.guarded) { "Mismatch: ${case.name}" }
        println("${case.name}: baseline=$baseline guarded=$guarded")
    }
    println("${cases.size}/${cases.size} diagnostic expectations matched; no live authentication performed")
}
