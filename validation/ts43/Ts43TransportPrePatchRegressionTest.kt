package org.microg.gms.constellation.core.verification

import android.content.Context
import android.content.pm.PackageInfo
import android.content.pm.PackageManager
import android.telephony.TelephonyManager
import okhttp3.Cookie
import okhttp3.HttpUrl.Companion.toHttpUrl
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Protocol
import okhttp3.Response
import okhttp3.ResponseBody
import okhttp3.ResponseBody.Companion.toResponseBody
import okio.Buffer
import okio.BufferedSource
import okio.Source
import okio.Timeout
import okio.buffer
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.microg.gms.constellation.core.proto.ServiceEntitlementRequest
import org.microg.gms.constellation.core.verification.ts43.EapAkaService
import org.mockito.ArgumentMatchers.anyString
import org.mockito.Mockito.doReturn
import org.mockito.Mockito.mock
import org.mockito.Mockito.spy
import org.mockito.Mockito.`when`
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import java.io.IOException
import java.lang.reflect.InvocationTargetException
import java.util.concurrent.atomic.AtomicInteger

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class Ts43TransportPrePatchRegressionTest {
    private val context = mock(Context::class.java)
    private val telephony = mock(TelephonyManager::class.java)

    init {
        val packages = mock(PackageManager::class.java)
        val info = mock(PackageInfo::class.java).apply { versionName = "test" }
        `when`(context.packageName).thenReturn("org.example.test")
        `when`(context.packageManager).thenReturn(packages)
        `when`(packages.getPackageInfo("org.example.test", 0)).thenReturn(info)
        `when`(telephony.simOperator).thenReturn("310260")
        `when`(telephony.subscriberId).thenReturn("310260000000000")
        `when`(telephony.imei).thenReturn("000000000000001")
    }

    @Test
    fun expiredCookieMustNotBeReturned() {
        val method = Class.forName("org.microg.gms.constellation.core.verification.Ts43VerifierKt")
            .declaredMethods.single { it.name == "newTs43HttpClient" }
            .apply { isAccessible = true }
        val client = method.invoke(null) as OkHttpClient
        val url = "https://carrier.example/ts43".toHttpUrl()
        val expired = Cookie.Builder()
            .name("eInfo")
            .value("stale")
            .hostOnlyDomain("carrier.example")
            .path("/")
            .expiresAt(System.currentTimeMillis() - 1_000)
            .build()

        client.cookieJar.saveFromResponse(url, listOf(expired))

        assertTrue(client.cookieJar.loadForRequest(url).isEmpty())
    }

    @Test
    fun eapBodyReadIOExceptionMustBeMappedToTs43NetworkError() {
        val body = object : ResponseBody() {
            override fun contentType() = "application/json".toMediaType()
            override fun contentLength() = -1L
            override fun source(): BufferedSource = object : Source {
                override fun read(sink: Buffer, byteCount: Long): Long =
                    throw IOException("synthetic body read failure")

                override fun timeout(): Timeout = Timeout.NONE
                override fun close() = Unit
            }.buffer()
        }
        val client = OkHttpClient.Builder()
            .addInterceptor { chain ->
                Response.Builder()
                    .request(chain.request())
                    .protocol(Protocol.HTTP_1_1)
                    .code(200)
                    .message("OK")
                    .body(body)
                    .build()
            }
            .build()
        val history = mutableListOf<String>()
        val failure = runCatching {
            invokeBuildPayload(client, EapAkaService(telephony), history)
        }.exceptionOrNull()

        assertEquals("Ts43ApiException", failure?.javaClass?.simpleName)
        assertEquals(30, exceptionErrorCode(failure!!))
        assertEquals(-1, exceptionHttpStatus(failure))
    }

    @Test
    fun exhaustedEapRoundsMustNotRecordAnUnexecutedFourthRequest() {
        val requestCount = AtomicInteger()
        val responseBody = """{"eap-relay-packet":"server-challenge"}"""
        val client = OkHttpClient.Builder()
            .addInterceptor { chain ->
                requestCount.incrementAndGet()
                Response.Builder()
                    .request(chain.request())
                    .protocol(Protocol.HTTP_1_1)
                    .code(200)
                    .message("OK")
                    .body(responseBody.toResponseBody("application/json".toMediaType()))
                    .build()
            }
            .build()
        val eapAka = spy(EapAkaService(telephony))
        doReturn("client-response").`when`(eapAka).performSimAkaAuth(anyString(), anyString())
        val history = mutableListOf<String>()

        assertNull(invokeBuildPayload(client, eapAka, history))
        assertEquals(3, requestCount.get())
        assertEquals(3, history.count { it.startsWith("GET ") || it.startsWith("POST ") })
        assertEquals(3, history.count { it.startsWith("RESP ") })
    }

    private fun invokeBuildPayload(
        client: OkHttpClient,
        eapAkaService: EapAkaService,
        history: MutableList<String>
    ): Any? {
        val method = Class.forName("org.microg.gms.constellation.core.verification.Ts43VerifierKt")
            .declaredMethods.single { it.name == "buildOdsaRequestPayload" }
            .apply { isAccessible = true }
        return try {
            method.invoke(
                null,
                context,
                telephony,
                eapAkaService,
                client,
                history,
                "https://carrier.example/ts43",
                null,
                ServiceEntitlementRequest(),
                null
            )
        } catch (error: InvocationTargetException) {
            throw error.targetException
        }
    }

    private fun exceptionErrorCode(error: Throwable): Int {
        val value = error.javaClass.getDeclaredMethod("getErrorCode")
            .apply { isAccessible = true }
            .invoke(error)
        return value.javaClass.getDeclaredMethod("getValue").invoke(value) as Int
    }

    private fun exceptionHttpStatus(error: Throwable): Int =
        error.javaClass.getDeclaredMethod("getHttpStatus")
            .apply { isAccessible = true }
            .invoke(error) as Int
}
