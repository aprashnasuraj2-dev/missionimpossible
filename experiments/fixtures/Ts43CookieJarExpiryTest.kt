/*
 * SPDX-FileCopyrightText: 2026 aprashnasuraj2-dev
 * SPDX-License-Identifier: Apache-2.0
 */
package org.microg.gms.constellation.core.verification

import okhttp3.Cookie
import okhttp3.CookieJar
import okhttp3.HttpUrl.Companion.toHttpUrl
import okhttp3.OkHttpClient
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class Ts43CookieJarExpiryTest {
    private val url = "https://carrier.invalid/entitlement".toHttpUrl()

    private fun cookieJar(): CookieJar {
        val method = Class.forName(
            "org.microg.gms.constellation.core.verification.Ts43VerifierKt"
        ).getDeclaredMethod("newTs43HttpClient")
        method.isAccessible = true
        return (method.invoke(null) as OkHttpClient).cookieJar
    }

    private fun liveCookie(value: String = "live") = Cookie.Builder()
        .name("sid")
        .value(value)
        .hostOnlyDomain(url.host)
        .path("/")
        .build()

    private fun expiredCookie(value: String = "") = Cookie.Builder()
        .name("sid")
        .value(value)
        .hostOnlyDomain(url.host)
        .path("/")
        .expiresAt(1L)
        .build()

    @Test
    fun liveCookieRemainsAvailable() {
        val jar = cookieJar()
        jar.saveFromResponse(url, listOf(liveCookie()))
        assertEquals("live", jar.loadForRequest(url).single().value)
    }

    @Test
    fun alreadyExpiredCookieIsNotReturned() {
        val jar = cookieJar()
        jar.saveFromResponse(url, listOf(expiredCookie("stale")))
        assertTrue(jar.loadForRequest(url).isEmpty())
    }

    @Test
    fun deletionCookieEvictsExistingCookie() {
        val jar = cookieJar()
        jar.saveFromResponse(url, listOf(liveCookie()))
        assertEquals(1, jar.loadForRequest(url).size)

        jar.saveFromResponse(url, listOf(expiredCookie()))
        assertTrue(jar.loadForRequest(url).isEmpty())
    }

    @Test
    fun cookieThatExpiresAfterStorageIsNotReturned() {
        val jar = cookieJar()
        val soonExpired = Cookie.Builder()
            .name("short")
            .value("value")
            .hostOnlyDomain(url.host)
            .path("/")
            .expiresAt(System.currentTimeMillis() + 100L)
            .build()
        jar.saveFromResponse(url, listOf(soonExpired))
        Thread.sleep(250L)
        assertTrue(jar.loadForRequest(url).isEmpty())
    }
}
