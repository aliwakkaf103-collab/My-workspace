package com.a30.executive

import android.Manifest
import android.app.DownloadManager
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Environment
import android.view.ViewGroup
import android.webkit.CookieManager
import android.webkit.PermissionRequest
import android.webkit.URLUtil
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebStorage
import android.webkit.WebView
import android.widget.Toast
import androidx.activity.OnBackPressedCallback
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Surface
import androidx.compose.ui.Alignment
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.content.ContextCompat
import java.net.HttpURLConnection
import java.net.URL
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
class MainActivity : ComponentActivity(), WebHostCallbacks {
    @Inject lateinit var api: A30ApiService
    @Inject lateinit var tokenStore: TokenStore
    @Inject lateinit var prefs: PreferencesStore
    @Inject lateinit var shizuku: ShizukuAdapter

    private lateinit var web: WebView
    private var loading by mutableStateOf(true)
    private var pageProgress by mutableStateOf(0)
    private var errorMsg by mutableStateOf<String?>(null)
    private var settingsOpen by mutableStateOf(false)
    private var fileCallback: ValueCallback<Array<Uri>>? = null
    private var pendingMic: PermissionRequest? = null

    private val notifPermLauncher = registerForActivityResult(ActivityResultContracts.RequestPermission()) {}
    private val micLauncher = registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        val r = pendingMic
        pendingMic = null
        if (r != null) {
            if (granted) r.grant(arrayOf(PermissionRequest.RESOURCE_AUDIO_CAPTURE)) else r.deny()
        }
    }
    private val fileLauncher = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { res ->
        val uris = WebChromeClient.FileChooserParams.parseResult(res.resultCode, res.data)
        fileCallback?.onReceiveValue(uris)
        fileCallback = null
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            notifPermLauncher.launch(Manifest.permission.POST_NOTIFICATIONS)
        }
        web = WebView(this)
        WebHost.configure(web, this, DownloadBridge(applicationContext))
        warmUpApi()
        val googleReturn = WebPolicy.googleReturnUrl(intent?.dataString)
        if (googleReturn != null) web.loadUrl(googleReturn)
        else if (savedInstanceState == null) web.loadUrl(BuildConfig.WEB_URL) else web.restoreState(savedInstanceState)

        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                when {
                    settingsOpen -> settingsOpen = false
                    web.canGoBack() -> web.goBack()
                    else -> { isEnabled = false; onBackPressedDispatcher.onBackPressed() }
                }
            }
        })

        setContent {
            val lang by prefs.language.collectAsState(initial = "ar")
            val shizukuOptIn by prefs.shizukuOptIn.collectAsState(initial = false)
            val layoutDir = if (lang == "ar") LayoutDirection.Rtl else LayoutDirection.Ltr
            CompositionLocalProvider(LocalLayoutDirection provides layoutDir) {
                MaterialTheme {
                    Surface(modifier = Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
                        Box(Modifier.fillMaxSize().safeDrawingPadding()) {
                            AndroidView(factory = { web }, modifier = Modifier.fillMaxSize())
                            if (loading && errorMsg == null) LoadingOverlay(lang, pageProgress)
                            errorMsg?.let { ErrorOverlay(it, lang) { errorMsg = null; web.reload() } }
                            MenuHandle(lang, onReload = { errorMsg = null; web.reload() }, onSettings = { settingsOpen = true },
                                onBrowser = { openExternal(web.url ?: BuildConfig.WEB_URL) })
                            if (settingsOpen) {
                                SettingsScreen(
                                    lang = lang, shizukuOptIn = shizukuOptIn, prefs = prefs, shizuku = shizuku,
                                    onClose = { settingsOpen = false },
                                    onReload = { settingsOpen = false; errorMsg = null; web.reload() },
                                    onClearSession = {
                                        CookieManager.getInstance().removeAllCookies(null)
                                        WebStorage.getInstance().deleteAllData()
                                        settingsOpen = false
                                        web.loadUrl(BuildConfig.WEB_URL)
                                    },
                                )
                            }
                        }
                    }
                }
            }
        }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        // Return from Google sign-in in the system browser: hand the one-time ticket to the WebView.
        WebPolicy.googleReturnUrl(intent.dataString)?.let { web.loadUrl(it) }
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        web.saveState(outState)
    }

    override fun onPause() {
        CookieManager.getInstance().flush()
        web.onPause()
        super.onPause()
    }

    override fun onResume() {
        super.onResume()
        web.onResume()
    }

    override fun onDestroy() {
        (web.parent as? ViewGroup)?.removeView(web)
        web.destroy()
        super.onDestroy()
    }

    /** Wakes the free API instance while the static site is still loading. */
    private fun warmUpApi() {
        Thread {
            runCatching {
                val c = URL("https://${WebPolicy.API_HOST}/api/v1/readyz").openConnection() as HttpURLConnection
                c.connectTimeout = 60000
                c.readTimeout = 90000
                c.responseCode
                c.disconnect()
            }
        }.start()
    }

    override fun onLoading(loading: Boolean, progress: Int) { this.loading = loading; this.pageProgress = progress }
    override fun onError(message: String?) { errorMsg = message }

    override fun openExternal(url: String) {
        runCatching { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url))) }
    }

    override fun chooseFile(callback: ValueCallback<Array<Uri>>, params: WebChromeClient.FileChooserParams): Boolean {
        fileCallback?.onReceiveValue(null)
        fileCallback = callback
        return try {
            fileLauncher.launch(params.createIntent())
            true
        } catch (e: Exception) {
            fileCallback = null
            false
        }
    }

    override fun requestMic(request: PermissionRequest) {
        if (!request.resources.contains(PermissionRequest.RESOURCE_AUDIO_CAPTURE)) { request.deny(); return }
        // Only our own origin may use the microphone, never a page that slipped into the WebView.
        if (!WebPolicy.isInApp(request.origin?.toString())) { request.deny(); return }
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
            request.grant(arrayOf(PermissionRequest.RESOURCE_AUDIO_CAPTURE))
        } else {
            pendingMic = request
            micLauncher.launch(Manifest.permission.RECORD_AUDIO)
        }
    }

    override fun download(url: String, userAgent: String?, contentDisposition: String?, mime: String?) {
        if (url.startsWith("blob:")) {
            val name = URLUtil.guessFileName(url, contentDisposition, mime)
            web.evaluateJavascript(WebHost.blobScript(url, mime, name), null)
            return
        }
        if (!WebPolicy.isInApp(url)) { openExternal(url); return }
        runCatching {
            val name = WebPolicy.safeFileName(URLUtil.guessFileName(url, contentDisposition, mime), mime)
            val req = DownloadManager.Request(Uri.parse(url))
                .setMimeType(mime)
                .addRequestHeader("Cookie", CookieManager.getInstance().getCookie(url) ?: "")
                .addRequestHeader("User-Agent", userAgent ?: "")
                .setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED)
                .setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS, name)
            (getSystemService(DOWNLOAD_SERVICE) as DownloadManager).enqueue(req)
            Toast.makeText(this, "Downloading: $name", Toast.LENGTH_SHORT).show()
        }
    }
}

@Composable
private fun LoadingOverlay(lang: String, progress: Int) {
    val ar = lang == "ar"
    Surface(modifier = Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
        Column(Modifier.fillMaxSize().padding(32.dp), verticalArrangement = Arrangement.Center, horizontalAlignment = Alignment.CenterHorizontally) {
            Text("A30 AI Executive", style = MaterialTheme.typography.headlineMedium, color = MaterialTheme.colorScheme.onBackground)
            Text(WebPolicy.versionLabel(BuildConfig.VERSION_NAME, BuildConfig.VERSION_CODE), color = MaterialTheme.colorScheme.onBackground)
            Spacer(Modifier.height(24.dp))
            CircularProgressIndicator()
            Spacer(Modifier.height(16.dp))
            Text(
                if (ar) "جارٍ فتح الموقع... قد يستغرق الخادم المجاني حتى دقيقة ليستيقظ ($progress%)"
                else "Opening the site... the free server can take up to a minute to wake up ($progress%)",
                color = MaterialTheme.colorScheme.onBackground,
            )
        }
    }
}

@Composable
private fun ErrorOverlay(message: String, lang: String, onRetry: () -> Unit) {
    val ar = lang == "ar"
    Surface(modifier = Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
        Column(Modifier.fillMaxSize().padding(32.dp), verticalArrangement = Arrangement.Center, horizontalAlignment = Alignment.CenterHorizontally) {
            Text(if (ar) "تعذر فتح الموقع" else "Could not open the site", style = MaterialTheme.typography.headlineSmall, color = MaterialTheme.colorScheme.onBackground)
            Spacer(Modifier.height(8.dp))
            Text(message, color = MaterialTheme.colorScheme.error)
            Text(WebPolicy.versionLabel(BuildConfig.VERSION_NAME, BuildConfig.VERSION_CODE), color = MaterialTheme.colorScheme.onBackground)
            Spacer(Modifier.height(20.dp))
            Button(onClick = onRetry) { Text(if (ar) "إعادة المحاولة" else "Retry") }
        }
    }
}

@Composable
private fun BoxScope.MenuHandle(lang: String, onReload: () -> Unit, onSettings: () -> Unit, onBrowser: () -> Unit) {
    val ar = lang == "ar"
    var open by remember { mutableStateOf(false) }
    Box(Modifier.align(Alignment.CenterStart)) {
        Surface(
            modifier = Modifier.size(width = 22.dp, height = 48.dp).clickable { open = true },
            color = MaterialTheme.colorScheme.primary.copy(alpha = 0.55f),
            shape = RoundedCornerShape(topEnd = 12.dp, bottomEnd = 12.dp),
        ) { Box(contentAlignment = Alignment.Center) { Text("\u22EE", color = MaterialTheme.colorScheme.onPrimary) } }
        DropdownMenu(expanded = open, onDismissRequest = { open = false }) {
            DropdownMenuItem(text = { Text(if (ar) "تحديث الصفحة" else "Reload") }, onClick = { open = false; onReload() })
            DropdownMenuItem(text = { Text(if (ar) "الإعدادات والتحكم بالهاتف" else "Settings and phone control") }, onClick = { open = false; onSettings() })
            DropdownMenuItem(text = { Text(if (ar) "فتح في المتصفح" else "Open in browser") }, onClick = { open = false; onBrowser() })
        }
    }
}

@Composable
private fun SettingsScreen(
    lang: String,
    shizukuOptIn: Boolean,
    prefs: PreferencesStore,
    shizuku: ShizukuAdapter,
    onClose: () -> Unit,
    onReload: () -> Unit,
    onClearSession: () -> Unit,
) {
    val ar = lang == "ar"
    val scope = rememberCoroutineScope()
    Surface(modifier = Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
        Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Text(if (ar) "الإعدادات" else "Settings", style = MaterialTheme.typography.headlineSmall, color = MaterialTheme.colorScheme.onBackground)
            Text("A30 AI Executive " + WebPolicy.versionLabel(BuildConfig.VERSION_NAME, BuildConfig.VERSION_CODE), color = MaterialTheme.colorScheme.onBackground)
            Text(BuildConfig.WEB_URL, color = MaterialTheme.colorScheme.onBackground)
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Text(if (ar) "اللغة العربية (RTL)" else "Arabic (RTL) for this screen", color = MaterialTheme.colorScheme.onBackground)
                Switch(checked = ar, onCheckedChange = { isAr -> scope.launch { prefs.setLanguage(if (isAr) "ar" else "en") } })
            }
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Text("Shizuku", color = MaterialTheme.colorScheme.onBackground)
                Switch(checked = shizukuOptIn, onCheckedChange = { enabled ->
                    scope.launch {
                        prefs.setShizukuOptIn(enabled)
                        if (enabled) shizuku.requestPermissionIfOptedIn(true)
                    }
                })
            }
            Text("Shizuku: ${shizuku.checkStatus(shizukuOptIn)}", color = MaterialTheme.colorScheme.onBackground)
            com.a30.executive.phonecontrol.PhoneControlSection(lang)
            Button(onClick = onReload, modifier = Modifier.fillMaxWidth()) { Text(if (ar) "تحديث الموقع" else "Reload site") }
            Button(onClick = onClearSession, modifier = Modifier.fillMaxWidth()) { Text(if (ar) "مسح جلسة الموقع" else "Clear site session") }
            Button(onClick = onClose, modifier = Modifier.fillMaxWidth()) { Text(if (ar) "رجوع إلى الموقع" else "Back to site") }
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
