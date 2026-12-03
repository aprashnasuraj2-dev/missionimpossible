#!/usr/bin/env python3
from pathlib import Path

path = Path("play-services-constellation/core/src/main/kotlin/org/microg/gms/constellation/core/verification/Ts43Verifier.kt")
text = path.read_text()

old_eap = r'''    var currentRequest = Request.Builder()
        .url(initialUrl)
        .header("Accept", "application/vnd.gsma.eap-relay.v1.0+json")
        .header("User-Agent", userAgent)
        .header("Accept-Language", acceptLanguage)
        .build()
    httpHistory += "GET $initialUrl"

    for (round in 1..3) {
        val response = try {
            okHttpClient.newCall(currentRequest).execute()
        } catch (e: IOException) {
            Log.e(TAG, "Network error in EAP round $round", e)
            throw Ts43ApiException(
                errorCode = errorCode(30),
                httpStatus = -1,
                requestType = Ts43ChallengeResponseError.RequestType.TS43_REQUEST_TYPE_AUTH_API,
                cause = e
            )
        }

        response.use {
            val body = response.body?.string() ?: return null
            httpHistory += "RESP ${response.code} ${currentRequest.url}"
            if (!response.isSuccessful) {
                Log.w(TAG, "EAP round $round failed with code ${response.code}")
                throw Ts43ApiException(
                    errorCode = errorCode(31),
                    httpStatus = response.code,
                    requestType = Ts43ChallengeResponseError.RequestType.TS43_REQUEST_TYPE_AUTH_API
                )
            }

            val token = extractAuthToken(body)
            if (token != null) {
                return req.copy(authentication_token = token)
            }

            val eapRelayPacket = extractEapRelayPacket(body)
                ?: throw Ts43ApiException(
                    errorCode = errorCode(32),
                    httpStatus = response.code,
                    requestType = Ts43ChallengeResponseError.RequestType.TS43_REQUEST_TYPE_AUTH_API
                )

            val akaResponse = eapAkaService.performSimAkaAuth(eapRelayPacket, eapId)
                ?: return null

            val postBody = JSONObject().put("eap-relay-packet", akaResponse).toString()
            currentRequest = Request.Builder()
                .url(postUrl)
                .header(
                    "Accept",
                    "application/vnd.gsma.eap-relay.v1.0+json, text/vnd.wap.connectivity-xml"
                )
                .header("User-Agent", userAgent)
                .header("Content-Type", "application/vnd.gsma.eap-relay.v1.0+json")
                .header("Accept-Language", acceptLanguage)
                .post(
                    postBody.toByteArray().toRequestBody(
                        "application/vnd.gsma.eap-relay.v1.0+json".toMediaType()
                    )
                )
                .build()
            httpHistory += "POST $postUrl"
        }
    }
'''

new_eap = r'''    var currentRequest = Request.Builder()
        .url(initialUrl)
        .header("Accept", "application/vnd.gsma.eap-relay.v1.0+json")
        .header("User-Agent", userAgent)
        .header("Accept-Language", acceptLanguage)
        .build()

    for (round in 1..3) {
        httpHistory += "${currentRequest.method} ${currentRequest.url}"
        try {
            okHttpClient.newCall(currentRequest).execute().use { response ->
                val body = response.body?.string() ?: return null
                httpHistory += "RESP ${response.code} ${currentRequest.url}"
                if (!response.isSuccessful) {
                    Log.w(TAG, "EAP round $round failed with code ${response.code}")
                    throw Ts43ApiException(
                        errorCode = errorCode(31),
                        httpStatus = response.code,
                        requestType = Ts43ChallengeResponseError.RequestType.TS43_REQUEST_TYPE_AUTH_API
                    )
                }

                val token = extractAuthToken(body)
                if (token != null) {
                    return req.copy(authentication_token = token)
                }

                val eapRelayPacket = extractEapRelayPacket(body)
                    ?: throw Ts43ApiException(
                        errorCode = errorCode(32),
                        httpStatus = response.code,
                        requestType = Ts43ChallengeResponseError.RequestType.TS43_REQUEST_TYPE_AUTH_API
                    )

                val akaResponse = eapAkaService.performSimAkaAuth(eapRelayPacket, eapId)
                    ?: return null

                val postBody = JSONObject().put("eap-relay-packet", akaResponse).toString()
                currentRequest = Request.Builder()
                    .url(postUrl)
                    .header(
                        "Accept",
                        "application/vnd.gsma.eap-relay.v1.0+json, text/vnd.wap.connectivity-xml"
                    )
                    .header("User-Agent", userAgent)
                    .header("Content-Type", "application/vnd.gsma.eap-relay.v1.0+json")
                    .header("Accept-Language", acceptLanguage)
                    .post(
                        postBody.toByteArray().toRequestBody(
                            "application/vnd.gsma.eap-relay.v1.0+json".toMediaType()
                        )
                    )
                    .build()
            }
        } catch (e: IOException) {
            Log.e(TAG, "Network error in EAP round $round", e)
            throw Ts43ApiException(
                errorCode = errorCode(30),
                httpStatus = -1,
                requestType = Ts43ChallengeResponseError.RequestType.TS43_REQUEST_TYPE_AUTH_API,
                cause = e
            )
        }
    }
'''

old_client = r'''private fun newTs43HttpClient(): OkHttpClient {
    return OkHttpClient.Builder()
        .connectTimeout(30, TimeUnit.SECONDS)
        .readTimeout(30, TimeUnit.SECONDS)
        .followRedirects(false)
        .followSslRedirects(false)
        .cookieJar(object : CookieJar {
            private val cookieStore = mutableMapOf<String, MutableList<Cookie>>()

            override fun saveFromResponse(url: HttpUrl, cookies: List<Cookie>) {
                val existing = cookieStore.getOrPut(url.host) { mutableListOf() }
                for (cookie in cookies) {
                    existing.removeAll {
                        it.name == cookie.name &&
                                it.domain == cookie.domain &&
                                it.path == cookie.path
                    }
                    existing += cookie
                }
            }

            override fun loadForRequest(url: HttpUrl): List<Cookie> {
                return cookieStore[url.host]
                    ?.filter { cookie -> cookie.matches(url) }
                    .orEmpty()
            }
        })
        .build()
}
'''

new_client = r'''internal class Ts43CookieJar(
    private val nowMillis: () -> Long = System::currentTimeMillis
) : CookieJar {
    private val cookieStore = mutableMapOf<String, MutableList<Cookie>>()

    override fun saveFromResponse(url: HttpUrl, cookies: List<Cookie>) {
        val now = nowMillis()
        val existing = cookieStore.getOrPut(url.host) { mutableListOf() }
        existing.removeAll { it.expiresAt <= now }
        for (cookie in cookies) {
            existing.removeAll {
                it.name == cookie.name &&
                        it.domain == cookie.domain &&
                        it.path == cookie.path
            }
            if (cookie.expiresAt > now) {
                existing += cookie
            }
        }
        if (existing.isEmpty()) {
            cookieStore.remove(url.host)
        }
    }

    override fun loadForRequest(url: HttpUrl): List<Cookie> {
        val existing = cookieStore[url.host] ?: return emptyList()
        val now = nowMillis()
        existing.removeAll { it.expiresAt <= now }
        if (existing.isEmpty()) {
            cookieStore.remove(url.host)
            return emptyList()
        }
        return existing.filter { cookie -> cookie.matches(url) }
    }
}

private fun newTs43HttpClient(): OkHttpClient {
    return OkHttpClient.Builder()
        .connectTimeout(30, TimeUnit.SECONDS)
        .readTimeout(30, TimeUnit.SECONDS)
        .followRedirects(false)
        .followSslRedirects(false)
        .cookieJar(Ts43CookieJar())
        .build()
}
'''

for name, old in (("EAP loop", old_eap), ("HTTP client", old_client)):
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{name}: expected exact preimage once, found {count}")

text = text.replace(old_eap, new_eap)
text = text.replace(old_client, new_client)
path.write_text(text)
