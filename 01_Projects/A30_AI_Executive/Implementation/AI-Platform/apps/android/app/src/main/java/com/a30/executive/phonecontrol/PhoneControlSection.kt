package com.a30.executive.phonecontrol

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.a30.executive.BuildConfig
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/** Pair screen: tenant slug + one-time code from the web UI. The token goes straight to encrypted storage and is never shown or logged. */
@Composable
fun PhoneControlSection(lang: String) {
    val context = LocalContext.current
    val store = remember { EncryptedDeviceTokenStore(context) }
    val scope = rememberCoroutineScope()
    var paired by remember { mutableStateOf(!store.token().isNullOrEmpty()) }
    var running by remember { mutableStateOf(false) }
    var slug by remember { mutableStateOf("") }
    var code by remember { mutableStateOf("") }
    var message by remember { mutableStateOf<String?>(null) }
    val ar = lang == "ar"

    Column(modifier = Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Spacer(Modifier.height(16.dp))
        Text(if (ar) "التحكم بالهاتف (تجريبي)" else "Phone control (experimental)", style = MaterialTheme.typography.titleMedium)
        if (!paired) {
            OutlinedTextField(value = slug, onValueChange = { slug = it }, label = { Text(if (ar) "معرّف المساحة" else "Workspace slug") }, singleLine = true, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(value = code, onValueChange = { code = it }, label = { Text(if (ar) "رمز الاقتران" else "Pairing code") }, singleLine = true, modifier = Modifier.fillMaxWidth())
            Button(
                enabled = slug.isNotBlank() && code.isNotBlank(),
                onClick = {
                    scope.launch {
                        val api = DeviceApiClient(BuildConfig.API_BASE_URL, OkHttpTransport())
                        val res = withContext(Dispatchers.IO) { api.pair(slug, code) }
                        when (res) {
                            is PairOutcome.Paired -> {
                                withContext(Dispatchers.IO) { store.save(res.device) }
                                code = ""
                                paired = true
                                message = if (ar) "تم الاقتران" else "Paired"
                            }
                            is PairOutcome.Rejected -> message = if (ar) "الرمز غير صالح أو منتهي" else "Code invalid, used or expired"
                            PairOutcome.RateLimited -> message = if (ar) "محاولات كثيرة، حاول لاحقا" else "Too many attempts, try later"
                            PairOutcome.NetworkError -> message = if (ar) "تعذر الاتصال" else "Network error"
                        }
                    }
                },
                modifier = Modifier.fillMaxWidth(),
            ) { Text(if (ar) "اقتران" else "Pair") }
        } else {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(onClick = {
                    if (running) { PhoneControlService.stop(context); running = false } else { PhoneControlService.start(context); running = true }
                }) { Text(if (running) (if (ar) "إيقاف" else "Stop") else (if (ar) "تشغيل" else "Start")) }
                Button(onClick = {
                    PhoneControlService.stop(context)
                    store.clear()
                    running = false
                    paired = false
                    message = null
                }) { Text(if (ar) "إلغاء الاقتران" else "Unpair") }
            }
        }
        message?.let { Text(it) }
    }
}
