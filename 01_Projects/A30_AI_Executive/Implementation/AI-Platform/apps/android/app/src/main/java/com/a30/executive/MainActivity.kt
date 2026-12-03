package com.a30.executive

import android.Manifest
import android.os.Build
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import com.a30.executive.data.local.PreferencesStore
import com.a30.executive.analytics.A30Analytics
import com.a30.executive.data.remote.A30ApiService
import com.a30.executive.data.remote.LogoutRequest
import com.a30.executive.data.remote.PlanRequestDto
import com.a30.executive.data.remote.SessionCreateRequest
import com.a30.executive.data.security.TokenStore
import com.a30.executive.shizuku.ShizukuAdapter
import dagger.hilt.android.AndroidEntryPoint
import kotlinx.coroutines.launch
import java.util.UUID
import javax.inject.Inject

@AndroidEntryPoint
class MainActivity : ComponentActivity() {
    @Inject lateinit var api: A30ApiService
    @Inject lateinit var tokenStore: TokenStore
    @Inject lateinit var prefs: PreferencesStore
    @Inject lateinit var shizuku: ShizukuAdapter

    private val notifPermLauncher = registerForActivityResult(ActivityResultContracts.RequestPermission()) {}

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            notifPermLauncher.launch(Manifest.permission.POST_NOTIFICATIONS)
        }

        setContent {
            val lang by prefs.language.collectAsState(initial = "ar")
            val shizukuOptIn by prefs.shizukuOptIn.collectAsState(initial = false)
            val layoutDir = if (lang == "ar") LayoutDirection.Rtl else LayoutDirection.Ltr

            CompositionLocalProvider(LocalLayoutDirection provides layoutDir) {
                MaterialTheme {
                  androidx.compose.material3.Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background,
                    contentColor = MaterialTheme.colorScheme.onBackground,
                  ) {
                    A30RootScreen(
                        api = api,
                        tokenStore = tokenStore,
                        prefs = prefs,
                        shizuku = shizuku,
                        lang = lang,
                        shizukuOptIn = shizukuOptIn,
                    )
                  }
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun A30RootScreen(
    api: A30ApiService,
    tokenStore: TokenStore,
    prefs: PreferencesStore,
    shizuku: ShizukuAdapter,
    lang: String,
    shizukuOptIn: Boolean,
) {
    val scope = rememberCoroutineScope()
    var authenticated by remember { mutableStateOf(!tokenStore.getAccessToken().isNullOrBlank()) }
    var tab by remember { mutableStateOf("dashboard") }
    var statusMsg by remember { mutableStateOf<String?>(null) }
    var busy by remember { mutableStateOf(false) }

    var email by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }

    var tasks by remember { mutableStateOf<List<Map<String, Any>>>(emptyList()) }
    var approvals by remember { mutableStateOf<List<Map<String, Any>>>(emptyList()) }
    var agents by remember { mutableStateOf<List<Map<String, Any>>>(emptyList()) }
    var memories by remember { mutableStateOf<List<Map<String, Any>>>(emptyList()) }
    var notifications by remember { mutableStateOf<List<Map<String, Any>>>(emptyList()) }
    var projectId by remember { mutableStateOf("") }
    var promptText by remember { mutableStateOf("") }

    suspend fun loadData() {
        try {
            val projs = api.listProjects().data.items
            if (projs.isNotEmpty() && projectId.isEmpty()) projectId = projs.first()["id"].toString()
            tasks = api.listTasks().data.items
            approvals = api.listApprovals().data.items
            agents = api.listAgentCatalog().data.items
            memories = api.searchMemory().data.items
            notifications = api.listNotifications().data.items
            statusMsg = null
        } catch (e: Exception) {
            statusMsg = describeNetworkError(e, lang)
        }
    }

    LaunchedEffect(authenticated, tab) {
        if (authenticated) A30Analytics.capture("app_screen_viewed", mapOf("screen" to tab))
    }

    LaunchedEffect(authenticated) {
        if (authenticated) {
            tokenStore.getUserId()?.takeIf { it.isNotBlank() }?.let(A30Analytics::identifyUser)
            loadData()
        }
    }

    if (!authenticated) {
        Column(
            modifier = Modifier.fillMaxSize().padding(24.dp),
            verticalArrangement = Arrangement.Center,
        ) {
            Text(if (lang == "ar") "تسجيل الدخول — A30 AI Executive" else "A30 AI Executive — Sign In", color = MaterialTheme.colorScheme.onBackground, style = MaterialTheme.typography.headlineSmall)
            Text("v${BuildConfig.VERSION_NAME} (${BuildConfig.VERSION_CODE}) · ${BuildConfig.API_BASE_URL.substringAfter("://").substringBefore("/")}", color = MaterialTheme.colorScheme.onBackground)
            Spacer(Modifier.height(12.dp))
            statusMsg?.let { Text(it, color = MaterialTheme.colorScheme.error) }
            OutlinedTextField(value = email, onValueChange = { email = it }, label = { Text(if (lang == "ar") "البريد" else "Email") }, modifier = Modifier.fillMaxWidth())
            Spacer(Modifier.height(8.dp))
            OutlinedTextField(value = password, onValueChange = { password = it }, label = { Text(if (lang == "ar") "كلمة المرور" else "Password") }, visualTransformation = PasswordVisualTransformation(), modifier = Modifier.fillMaxWidth())
            Spacer(Modifier.height(14.dp))
            Button(
                onClick = {
                    if (busy) return@Button
                    busy = true
                    statusMsg = if (lang == "ar") "جارٍ الاتصال بالخادم... قد يستغرق ١ دقيقة إن كان نائماً" else "Connecting... the free server may need up to a minute to wake up"
                    scope.launch {
                        try {
                            val res = api.login(SessionCreateRequest(email.trim(), password, UUID.randomUUID().toString()))
                            tokenStore.saveSession(res.data.access_token, res.data.refresh_token, res.data.tenant_id, res.data.user_id)
                            password = ""
                            statusMsg = null
                            authenticated = true
                        } catch (e: Exception) {
                            statusMsg = describeNetworkError(e, lang)
                        } finally {
                            busy = false
                        }
                    }
                },
                modifier = Modifier.fillMaxWidth(),
            ) {
                Text(if (busy) "..." else if (lang == "ar") "دخول" else "Sign In")
            }
        }
        return
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("A30 AI Executive") },
                actions = {
                    Button(onClick = {
                        scope.launch {
                            try { api.logout(LogoutRequest(tokenStore.getRefreshToken())) } catch (_: Exception) {}
                            tokenStore.clear()
                            A30Analytics.reset()
                            authenticated = false
                        }
                    }) { Text(if (lang == "ar") "خروج" else "Logout") }
                },
            )
        },
        bottomBar = {
            NavigationBar {
                listOf("dashboard" to "الرئيسية", "tasks" to "المهام", "approvals" to "الموافقات", "agents" to "الوكلاء", "settings" to "الإعدادات").forEach { (id, label) ->
                    NavigationBarItem(
                        selected = tab == id,
                        onClick = { tab = id },
                        icon = { Text(label.take(1)) },
                        label = { Text(label) },
                    )
                }
            }
        },
    ) { padding ->
        Column(modifier = Modifier.fillMaxSize().padding(padding).padding(16.dp)) {
            statusMsg?.let { Text(it, color = MaterialTheme.colorScheme.error) }
            when (tab) {
                "dashboard" -> {
                    Text("Tasks: ${tasks.size} | Agents: ${agents.size} | Memories: ${memories.size} | Notifications: ${notifications.size}")
                }
                "tasks" -> {
                    Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OutlinedTextField(value = promptText, onValueChange = { promptText = it }, modifier = Modifier.weight(1f), label = { Text("أمر للوكيل") })
                        Button(onClick = {
                            scope.launch {
                                if (projectId.isNotEmpty() && promptText.isNotBlank()) {
                                    A30Analytics.capture("task_plan_requested", mapOf("source" to "android"))
                                    api.planTask(PlanRequestDto(projectId, promptText.trim(), true))
                                    promptText = ""
                                    loadData()
                                }
                            }
                        }) { Text("تنفيذ") }
                    }
                    Spacer(Modifier.height(10.dp))
                    LazyColumn {
                        items(tasks) { tk ->
                            Card(modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
                                Text("${tk["title"]} — [${tk["status"]}]", modifier = Modifier.padding(12.dp))
                            }
                        }
                    }
                }
                "approvals" -> {
                    LazyColumn {
                        items(approvals) { ap ->
                            Card(modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
                                Text("${ap["action_type"]} (${ap["risk_level"]}) — ${ap["status"]}", modifier = Modifier.padding(12.dp))
                            }
                        }
                    }
                }
                "agents" -> {
                    LazyColumn {
                        items(agents) { ag ->
                            Card(modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
                                Text("${ag["name_ar"] ?: ag["agent_key"]}", modifier = Modifier.padding(12.dp))
                            }
                        }
                    }
                }
                "settings" -> {
                    Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                        Text(if (lang == "ar") "اللغة العربية (RTL)" else "English (LTR)")
                        Switch(checked = lang == "ar", onCheckedChange = { isAr -> scope.launch { prefs.setLanguage(if (isAr) "ar" else "en") } })
                    }
                    Spacer(Modifier.height(12.dp))
                    Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                        Text("Shizuku (اختياري)")
                        Switch(checked = shizukuOptIn, onCheckedChange = { enabled ->
                            scope.launch {
                                prefs.setShizukuOptIn(enabled)
                                if (enabled) shizuku.requestPermissionIfOptedIn(true)
                            }
                        })
                    }
                    Text("Shizuku Status: ${shizuku.checkStatus(shizukuOptIn)}")
                    com.a30.executive.phonecontrol.PhoneControlSection(lang)
                }
            }
        }
    }
}
