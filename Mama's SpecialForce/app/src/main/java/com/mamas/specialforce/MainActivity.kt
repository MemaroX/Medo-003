package com.mamas.specialforce

import android.app.NotificationChannel
import android.app.NotificationManager
import android.content.Context
import android.media.MediaPlayer
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.util.Log
import android.widget.Button
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import okhttp3.Call
import okhttp3.Callback
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody
import okhttp3.Response
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import org.json.JSONObject
import java.io.IOException

class MainActivity : AppCompatActivity() {

    private val CHANNEL_ID = "mama_special_force_channel"
    private val NOTIFICATION_ID = 101

    // --- PC Listener Configuration ---
    // IMPORTANT: Replace "YOUR_PC_IP_ADDRESS" with the actual IP address of your PC.
    // You can find your PC's IP address by opening Command Prompt (Windows) and typing 'ipconfig',
    // or Terminal (macOS/Linux) and typing 'ifconfig' or 'ip addr'.
    // Ensure your PC and Android device are on the same local network.
    private val PC_IP_ADDRESS = "192.168.1.8"
    private val PC_PORT = 8000 // This port must match the port your PC listener is running on.
    private val TAG = "MamaSpecialForce"

    private val client = OkHttpClient()
    private lateinit var statusTextView: TextView
    private lateinit var acknowledgeButton: Button

    private lateinit var pollingHandler: Handler
    private lateinit var pollingRunnable: Runnable
    private var isPolling = false

    // WARNING: Polling every 20ms will cause significant battery drain and network overhead.
    // This is implemented as per user request for "less cost coding" but is not recommended for production.
    private val POLLING_INTERVAL_MS = 200L

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        createNotificationChannel()

        val callMamaButton: Button = findViewById(R.id.callMamaButton)
        statusTextView = findViewById(R.id.statusTextView)
        acknowledgeButton = findViewById(R.id.acknowledgeButton)

        callMamaButton.setOnClickListener {
            sendNotification()
            sendPcNotification() // Also send notification to PC
        }

        acknowledgeButton.setOnClickListener {
            sendAcknowledgeRequest()
        }
    }

    override fun onDestroy() {
        super.onDestroy()
        stopPollingForAcknowledgment()
    }

    private fun createNotificationChannel() {
        // Create the NotificationChannel, but only on API 26+ because
        // the NotificationChannel class is new and not in the support library
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val name = getString(R.string.app_name)
            val descriptionText = "Notification channel for Mama's SpecialForce app"
            val importance = NotificationManager.IMPORTANCE_HIGH
            val channel = NotificationChannel(CHANNEL_ID, name, importance).apply {
                description = descriptionText
            }
            // Register the channel with the system
            val notificationManager: NotificationManager = 
                getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            notificationManager.createNotificationChannel(channel)
        }
    }

    private fun sendNotification() {
        val builder = NotificationCompat.Builder(this, CHANNEL_ID)
            .setSmallIcon(R.mipmap.ic_launcher_round) // Use a round icon for consistency
            .setContentTitle("Mama Needs You!")
            .setContentText("Your Mama is calling you. Please check on her.")
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setVibrate(longArrayOf(1000, 1000, 1000, 1000, 1000)) // Vibrate for 5 seconds
            .setLights(0xFFFF0000.toInt(), 3000, 3000) // Red light for 3 seconds, off for 3 seconds
            .setAutoCancel(true) // Automatically removes the notification when the user taps it

        with(NotificationManagerCompat.from(this)) {
            // notificationId is a unique int for each notification that you must define
            notify(NOTIFICATION_ID, builder.build())
        }
    }

    private fun sendPcNotification() {
        if (PC_IP_ADDRESS == "YOUR_PC_IP_ADDRESS") {
            Log.e(TAG, "PC_IP_ADDRESS is not configured. Please update MainActivity.kt")
            runOnUiThread { statusTextView.text = "Error: PC IP Address not configured!" }
            return
        }

        val url = "http://$PC_IP_ADDRESS:$PC_PORT/play_sound"
        val requestBody = RequestBody.create("text/plain".toMediaTypeOrNull(), byteArrayOf())
        val request = Request.Builder()
            .url(url)
            .post(requestBody)
            .build()

        runOnUiThread { statusTextView.text = "Sending signal to PC..." }

        client.newCall(request).enqueue(object : Callback {
            override fun onFailure(call: Call, e: IOException) {
                Log.e(TAG, "Failed to send PC notification: ${e.message}", e)
                runOnUiThread { statusTextView.text = "Failed to reach PC: ${e.message}" }
            }

            override fun onResponse(call: Call, response: Response) {
                if (response.isSuccessful) {
                    Log.d(TAG, "PC notification sent successfully: ${response.body?.string()}")
                    runOnUiThread { statusTextView.text = "Signal sent to PC successfully! Starting polling..." }
                    startPollingForAcknowledgment()
                } else {
                    Log.e(TAG, "PC notification failed: ${response.code} - ${response.message}")
                    runOnUiThread { statusTextView.text = "PC responded with error: ${response.code}" }
                }
                response.close()
            }
        })
    }

    private fun sendAcknowledgeRequest() {
        if (PC_IP_ADDRESS == "YOUR_PC_IP_ADDRESS") {
            Log.e(TAG, "PC_IP_ADDRESS is not configured. Please update MainActivity.kt")
            runOnUiThread { statusTextView.text = "Error: PC IP Address not configured!" }
            return
        }

        val url = "http://$PC_IP_ADDRESS:$PC_PORT/acknowledge"
        val requestBody = RequestBody.create("text/plain".toMediaTypeOrNull(), byteArrayOf())
        val request = Request.Builder()
            .url(url)
            .post(requestBody)
            .build()

        runOnUiThread { statusTextView.text = "Sending acknowledgment to PC..." }

        client.newCall(request).enqueue(object : Callback {
            override fun onFailure(call: Call, e: IOException) {
                Log.e(TAG, "Failed to send acknowledgment: ${e.message}", e)
                runOnUiThread { statusTextView.text = "Failed to acknowledge PC: ${e.message}" }
            }

            override fun onResponse(call: Call, response: Response) {
                if (response.isSuccessful) {
                    Log.d(TAG, "Acknowledgment sent successfully: ${response.body?.string()}")
                    runOnUiThread { statusTextView.text = "Acknowledgment sent to PC!" }
                } else {
                    Log.e(TAG, "Acknowledgment failed: ${response.code} - ${response.message}")
                    runOnUiThread { statusTextView.text = "PC acknowledgment error: ${response.code}" }
                }
                response.close()
            }
        })
    }

    private fun playBeepSound() {
        Log.d(TAG, "Attempting to play beep sound.")
        try {
            val mediaPlayer = MediaPlayer.create(this, R.raw.beep)
            if (mediaPlayer == null) {
                Log.e(TAG, "MediaPlayer.create returned null. Resource R.raw.beep might be missing or corrupted.")
                runOnUiThread { statusTextView.text = "Error: Beep sound resource missing!" }
                return
            }
            mediaPlayer.start()
            runOnUiThread { Toast.makeText(this, "Playing beep sound!", Toast.LENGTH_SHORT).show() }
            mediaPlayer.setOnCompletionListener { mp ->
                mp.release()
                Log.d(TAG, "Beep sound playback completed and MediaPlayer released.")
            }
        } catch (e: Exception) {
            Log.e(TAG, "Error playing beep sound: ${e.message}", e)
            runOnUiThread { statusTextView.text = "Error playing beep sound!" }
        }
    }

    private fun startPollingForAcknowledgment() {
        if (isPolling) return
        isPolling = true
        pollingHandler = Handler(Looper.getMainLooper())
        pollingRunnable = object : Runnable {
            override fun run() {
                val url = "http://$PC_IP_ADDRESS:$PC_PORT/acknowledgment"
                val request = Request.Builder().url(url).get().build()

                client.newCall(request).enqueue(object : Callback {
                    override fun onFailure(call: Call, e: IOException) {
                        Log.e(TAG, "Polling failed: ${e.message}", e)
                        runOnUiThread { statusTextView.text = "Polling error: ${e.message}" }
                        // Continue polling even on failure, as it might be temporary
                        pollingHandler.postDelayed(pollingRunnable, POLLING_INTERVAL_MS)
                    }

                    override fun onResponse(call: Call, response: Response) {
                        if (response.isSuccessful) {
                            val responseBody = response.body?.string()
                            try {
                                val json = JSONObject(responseBody)
                                val acknowledged = json.getBoolean("acknowledged")
                                if (acknowledged) {
                                    runOnUiThread { statusTextView.text = "PC Acknowledged!" }
                                    playBeepSound() // Play beep sound when acknowledged
                                    stopPollingForAcknowledgment()
                                } else {
                                    // Not yet acknowledged, continue polling
                                    pollingHandler.postDelayed(pollingRunnable, POLLING_INTERVAL_MS)
                                }
                            } catch (e: Exception) {
                                Log.e(TAG, "Error parsing polling response: ${e.message}", e)
                                runOnUiThread { statusTextView.text = "Polling parse error!" }
                                pollingHandler.postDelayed(pollingRunnable, POLLING_INTERVAL_MS)
                            }
                        } else {
                            Log.e(TAG, "Polling failed: ${response.code} - ${response.message}")
                            runOnUiThread { statusTextView.text = "Polling error: ${response.code}" }
                            pollingHandler.postDelayed(pollingRunnable, POLLING_INTERVAL_MS)
                        }
                        response.close()
                    }
                })
            }
        }
        pollingHandler.postDelayed(pollingRunnable, POLLING_INTERVAL_MS)
        runOnUiThread { statusTextView.text = "Polling for PC acknowledgment..." }
    }

    private fun stopPollingForAcknowledgment() {
        if (isPolling) {
            pollingHandler.removeCallbacks(pollingRunnable)
            isPolling = false
            Log.d(TAG, "Stopped polling for PC acknowledgment.")
        }
    }
}
