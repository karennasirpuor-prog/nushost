package ir.arn.smsgateway

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Intent
import android.os.Build
import android.os.IBinder
import android.telephony.SmsManager
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

class GatewayService : Service() {
    private val executor = Executors.newSingleThreadScheduledExecutor()
    private val client = OkHttpClient.Builder().callTimeout(20, TimeUnit.SECONDS).build()
    private var baseUrl = ""
    private var token = ""
    @Suppress("DEPRECATION")
    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        baseUrl = (intent?.getStringExtra("base_url") ?: "").trimEnd('/')
        token = intent?.getStringExtra("token") ?: ""
        if (!baseUrl.startsWith("https://") || token.length < 32) { stopSelf(); return START_NOT_STICKY }
        createChannel()
        startForeground(41, Notification.Builder(this, "arn_sms").setContentTitle("ARN SMS Gateway").setContentText("درگاه پیامک فعال است").setSmallIcon(android.R.drawable.stat_notify_chat).build())
        executor.scheduleWithFixedDelay({ pollOnce() }, 0, 15, TimeUnit.SECONDS)
        return START_STICKY
    }
    private fun pollOnce() {
        try {
            val request = Request.Builder().url("$baseUrl/api/sms/next/").header("Authorization", "Bearer $token").get().build()
            client.newCall(request).execute().use { response ->
                if (!response.isSuccessful) return
                val root = JSONObject(response.body?.string() ?: "{}")
                if (root.isNull("message")) return
                val msg = root.getJSONObject("message")
                val id = msg.getLong("id")
                val number = msg.getString("to")
                val body = msg.getString("body")
                try {
                    @Suppress("DEPRECATION")
                    val sms = SmsManager.getDefault()
                    val parts = sms.divideMessage(body)
                    sms.sendMultipartTextMessage(number, null, parts, null, null)
                    report(id, "sent", "")
                } catch (e: Exception) {
                    report(id, "failed", e.message ?: "send_failed")
                }
            }
        } catch (_: Exception) { /* Network errors are retried on the next poll. */ }
    }
    private fun report(id: Long, status: String, error: String) {
        val json = JSONObject().put("id", id).put("status", status).put("error", error)
        val body = json.toString().toRequestBody("application/json".toMediaType())
        val request = Request.Builder().url("$baseUrl/api/sms/result/").header("Authorization", "Bearer $token").post(body).build()
        client.newCall(request).execute().close()
    }
    private fun createChannel() {
        if (Build.VERSION.SDK_INT >= 26) {
            val manager = getSystemService(NotificationManager::class.java)
            manager.createNotificationChannel(NotificationChannel("arn_sms", "ARN SMS", NotificationManager.IMPORTANCE_LOW))
        }
    }
    override fun onDestroy() { executor.shutdownNow(); super.onDestroy() }
    override fun onBind(intent: Intent?): IBinder? = null
}
