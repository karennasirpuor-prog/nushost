package ir.arn.smsgateway

import android.Manifest
import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast

class MainActivity : Activity() {
    private lateinit var url: EditText
    private lateinit var token: EditText
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val layout = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(32, 48, 32, 24) }
        layout.addView(TextView(this).apply { text = "ARN SMS Gateway"; textSize = 24f })
        url = EditText(this).apply { hint = "HTTPS URL فروشگاه، مثال https://shop.example.ir"; setSingleLine() }
        token = EditText(this).apply { hint = "توکن دستگاه (محرمانه)"; setSingleLine() }
        layout.addView(url); layout.addView(token)
        layout.addView(Button(this).apply {
            text = "شروع درگاه"
            setOnClickListener {
                if (url.text.isBlank() || token.text.isBlank()) {
                    Toast.makeText(this@MainActivity, "آدرس و توکن لازم است", Toast.LENGTH_LONG).show()
                    return@setOnClickListener
                }
                if (checkSelfPermission(Manifest.permission.SEND_SMS) != PackageManager.PERMISSION_GRANTED) {
                    requestPermissions(arrayOf(Manifest.permission.SEND_SMS), 7)
                    return@setOnClickListener
                }
                startGateway()
            }
        })
        setContentView(layout)
    }
    private fun startGateway() {
        val intent = Intent(this, GatewayService::class.java)
            .putExtra("base_url", url.text.toString().trim())
            .putExtra("token", token.text.toString().trim())
        if (Build.VERSION.SDK_INT >= 26) startForegroundService(intent) else startService(intent)
        Toast.makeText(this, "درگاه فعال شد", Toast.LENGTH_LONG).show()
    }
    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, results: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, results)
        if (requestCode == 7 && results.firstOrNull() == PackageManager.PERMISSION_GRANTED) startGateway()
    }
}
