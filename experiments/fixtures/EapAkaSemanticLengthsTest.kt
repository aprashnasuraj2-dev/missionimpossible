/*
 * the audit experimental regression fixture.
 * No live SIM, subscriber identifier, or network is used.
 */
package org.microg.gms.constellation.core.verification.ts43

import android.telephony.TelephonyManager
import android.util.Base64
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Test
import org.junit.runner.RunWith
import org.mockito.ArgumentMatchers.anyInt
import org.mockito.ArgumentMatchers.anyString
import org.mockito.Mockito
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import javax.crypto.Mac
import javax.crypto.spec.SecretKeySpec

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class EapAkaSemanticLengthsTest {
    private val validRes = ByteArray(8) { (0xA0 + it).toByte() }
    private val ck = ByteArray(16) { (0x10 + it).toByte() }
    private val ik = ByteArray(16) { (0x30 + it).toByte() }

    private fun challengePacket(identity: String): String {
        val rand = ByteArray(16) { 0x55 }
        val autn = ByteArray(16) { 0x66 }
        val attrs = byteArrayOf(1, 5, 0, 0) + rand + byteArrayOf(2, 5, 0, 0) + autn
        val macAttr = byteArrayOf(11, 5, 0, 0) + ByteArray(16)
        val len = 8 + attrs.size + macAttr.size
        val packet = byteArrayOf(1, 0x42, (len shr 8).toByte(), len.toByte(), 23, 1, 0, 0) +
                attrs + macAttr
        val kAut = Fips186Prf.deriveKeys(
            identity.toByteArray(Charsets.UTF_8), ik, ck
        )["K_aut"]!!
        val tag = Mac.getInstance("HmacSHA1").apply {
            init(SecretKeySpec(kAut, "HmacSHA1"))
        }.doFinal(packet).copyOf(16)
        System.arraycopy(tag, 0, packet, packet.size - tag.size, tag.size)
        return Base64.encodeToString(packet, Base64.NO_WRAP)
    }

    private fun serviceFor(response: ByteArray): EapAkaService {
        val tm = Mockito.mock(TelephonyManager::class.java)
        Mockito.`when`(tm.getIccAuthentication(anyInt(), anyInt(), anyString()))
            .thenReturn(Base64.encodeToString(response, Base64.NO_WRAP))
        return EapAkaService(tm)
    }

    private fun successResponse(
        res: ByteArray = validRes,
        ckValue: ByteArray = ck,
        ikValue: ByteArray = ik
    ): ByteArray = byteArrayOf(0xDB.toByte(), res.size.toByte()) + res +
            byteArrayOf(ckValue.size.toByte()) + ckValue +
            byteArrayOf(ikValue.size.toByte()) + ikValue

    private fun syncFailureResponse(autsSize: Int): ByteArray =
        byteArrayOf(0xDC.toByte(), autsSize.toByte()) + ByteArray(autsSize) { 0x66 }

    @Test
    fun rejectsSuccessResponsesWithOutOfRangeResLengths() {
        val identity = EapAkaService(Mockito.mock(TelephonyManager::class.java))
            .buildEapId("310260", "310260123456789")
        val challenge = challengePacket(identity)

        for (size in listOf(0, 3, 17)) {
            assertNull(
                "RES length $size must be rejected; TS 33.102 permits 4..16 octets",
                serviceFor(successResponse(res = ByteArray(size) { 0x22 }))
                    .performSimAkaAuth(challenge, identity)
            )
        }
    }

    @Test
    fun rejectsSuccessResponsesWithInvalidCkOrIkLength() {
        val identity = EapAkaService(Mockito.mock(TelephonyManager::class.java))
            .buildEapId("310260", "310260123456789")
        val challenge = challengePacket(identity)

        for (size in listOf(15, 17)) {
            assertNull(
                serviceFor(successResponse(ckValue = ByteArray(size) { 0x10 }))
                    .performSimAkaAuth(challenge, identity)
            )
            assertNull(
                serviceFor(successResponse(ikValue = ByteArray(size) { 0x30 }))
                    .performSimAkaAuth(challenge, identity)
            )
        }
    }

    @Test
    fun rejectsSyncFailureResponsesWithInvalidAutsLengths() {
        val identity = EapAkaService(Mockito.mock(TelephonyManager::class.java))
            .buildEapId("310260", "310260123456789")
        val challenge = challengePacket(identity)

        for (size in listOf(0, 13, 15)) {
            assertNull(
                "AUTS length $size must be rejected; RFC 4187 requires 14 octets",
                serviceFor(syncFailureResponse(size)).performSimAkaAuth(challenge, identity)
            )
        }
    }

    @Test
    fun preservesValidBoundaryResponses() {
        val identity = EapAkaService(Mockito.mock(TelephonyManager::class.java))
            .buildEapId("310260", "310260123456789")
        val challenge = challengePacket(identity)

        assertNotNull(
            serviceFor(successResponse(res = ByteArray(4) { 0x22 }))
                .performSimAkaAuth(challenge, identity)
        )
        assertNotNull(
            serviceFor(successResponse(res = ByteArray(16) { 0x22 }))
                .performSimAkaAuth(challenge, identity)
        )
        assertNotNull(
            serviceFor(syncFailureResponse(14)).performSimAkaAuth(challenge, identity)
        )
    }
}
