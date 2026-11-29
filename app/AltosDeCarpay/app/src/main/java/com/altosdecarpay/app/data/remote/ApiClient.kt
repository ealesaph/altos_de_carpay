package com.altosdecarpay.app.data.remote

import android.content.Context
import android.content.SharedPreferences
import com.altosdecarpay.app.BuildConfig
import com.google.gson.GsonBuilder
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.util.concurrent.TimeUnit

object ApiClient {

    const val URL_EMULADOR = "http://10.0.2.2:8000/api/v1/"
    const val URL_DISPOSITIVO_USB = "http://127.0.0.1:8000/api/v1/"
    private val URL_DEMO: String? get() = BuildConfig.SERVIDOR_DEMO.takeIf { it.isNotBlank() }?.let { normalizarUrl(it) }
    val DEFAULT_BASE_URL: String get() = URL_DEMO ?: if (esEmulador()) URL_EMULADOR else URL_DISPOSITIVO_USB
    private const val PREF_KEY_BASE_URL = "custom_base_url"

    private var retrofit: Retrofit? = null
    private var tokenManager: TokenManager? = null
    private var currentBaseUrl: String? = null

    fun esEmulador(): Boolean {
        val b = android.os.Build.FINGERPRINT + " " + android.os.Build.MODEL + " " + android.os.Build.PRODUCT + " " + android.os.Build.HARDWARE
        return listOf("generic", "emulator", "sdk_gphone", "ranchu", "goldfish", "google_sdk").any { b.contains(it, ignoreCase = true) }
    }

    fun tieneUrlPersonalizada(context: Context): Boolean =
        context.getSharedPreferences("altos_de_carpay_prefs", Context.MODE_PRIVATE).contains(PREF_KEY_BASE_URL)

    fun restablecerBaseUrl(context: Context) {
        context.getSharedPreferences("altos_de_carpay_prefs", Context.MODE_PRIVATE).edit().remove(PREF_KEY_BASE_URL).apply()
        retrofit = null
    }

    fun normalizarUrl(texto: String): String? {
        var t = texto.trim().trimEnd('/')
        if (t.isEmpty() || t.contains(' ')) return null
        if (!t.startsWith("http://") && !t.startsWith("https://")) t = "http://$t"
        val uri = try { java.net.URI(t) } catch (e: java.net.URISyntaxException) { return null }
        val host = uri.host ?: return null
        val puerto = if (uri.port != -1) ":${uri.port}" else if (uri.scheme == "https") "" else ":8000"
        val ruta = uri.path?.trimEnd('/')?.takeIf { it.isNotEmpty() } ?: "/api/v1"
        return "${uri.scheme}://$host$puerto$ruta/"
    }

    fun getBaseUrl(context: Context): String {
        val prefs = context.getSharedPreferences("altos_de_carpay_prefs", Context.MODE_PRIVATE)
        return prefs.getString(PREF_KEY_BASE_URL, DEFAULT_BASE_URL) ?: DEFAULT_BASE_URL
    }

    fun setBaseUrl(context: Context, newUrl: String) {
        val formatted = if (newUrl.endsWith("/")) newUrl else "$newUrl/"
        val prefs = context.getSharedPreferences("altos_de_carpay_prefs", Context.MODE_PRIVATE)
        prefs.edit().putString(PREF_KEY_BASE_URL, formatted).apply()
        retrofit = null
    }

    fun getTokenManager(context: Context): TokenManager {
        if (tokenManager == null) {
            tokenManager = TokenManager(context.applicationContext)
        }
        return tokenManager!!
    }

    fun usaRedLocal(context: Context): Boolean {
        val host = android.net.Uri.parse(getBaseUrl(context)).host?.lowercase() ?: return false
        if (host.endsWith(".local")) return true
        val partes = host.split(".").mapNotNull { it.toIntOrNull() }
        if (partes.size != 4) return false
        val (a, b) = partes[0] to partes[1]
        return a == 10 || (a == 172 && b in 16..31) || (a == 192 && b == 168) || (a == 169 && b == 254)
    }

    fun urlWeb(context: Context, ruta: String = "/"): String {
        val uri = android.net.Uri.parse(getBaseUrl(context))
        val puerto = if (uri.port == 8000 || uri.port == -1) "" else ":${uri.port}"
        return "${uri.scheme}://${uri.host}$puerto$ruta"
    }

    fun getApiService(context: Context): ApiService {
        val url = getBaseUrl(context)
        if (retrofit == null || currentBaseUrl != url) {
            currentBaseUrl = url
            val tm = getTokenManager(context)

            val depurable = (context.applicationInfo.flags and android.content.pm.ApplicationInfo.FLAG_DEBUGGABLE) != 0
            val logging = HttpLoggingInterceptor().apply {
                level = if (depurable) HttpLoggingInterceptor.Level.BASIC else HttpLoggingInterceptor.Level.NONE
                redactHeader("Authorization")
            }

            val client = OkHttpClient.Builder()
                .addInterceptor(AuthInterceptor(tm))
                .addInterceptor(logging)
                .authenticator(TokenAuthenticator(context.applicationContext, tm))
                .connectTimeout(30, TimeUnit.SECONDS)
                .readTimeout(30, TimeUnit.SECONDS)
                .writeTimeout(30, TimeUnit.SECONDS)
                .build()

            val gson = GsonBuilder()
                .setLenient()
                .create()

            retrofit = Retrofit.Builder()
                .baseUrl(url)
                .client(client)
                .addConverterFactory(GsonConverterFactory.create(gson))
                .build()
        }
        return retrofit!!.create(ApiService::class.java)
    }
}
