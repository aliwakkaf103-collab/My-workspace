package com.workspace.imagetopdf

import android.graphics.BitmapFactory
import android.graphics.Paint
import android.graphics.Rect
import android.graphics.pdf.PdfDocument
import android.net.Uri
import android.os.Bundle
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowDownward
import androidx.compose.material.icons.filled.ArrowUpward
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Image
import androidx.compose.material.icons.filled.PictureAsPdf
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.CenterAlignedTopAppBar
import androidx.compose.material3.Scaffold
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.platform.LocalContext
import java.io.IOException

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { ImagePdfApp() }
    }
}

private data class PickedImage(val uri: Uri, val displayName: String)

@OptIn(androidx.compose.material3.ExperimentalMaterial3Api::class)
@Composable
private fun ImagePdfApp() {
    val context = LocalContext.current
    val items = remember { mutableStateListOf<PickedImage>() }
    var landscape by remember { mutableStateOf(false) }
    var busy by remember { mutableStateOf(false) }

    val picker = rememberLauncherForActivityResult(ActivityResultContracts.GetMultipleContents()) { uris ->
        uris.forEach { uri ->
            if (items.none { it.uri == uri }) items.add(PickedImage(uri, uri.lastPathSegment?.substringAfterLast('/') ?: "Image"))
        }
    }
    var pendingPdf by remember { mutableStateOf<ByteArray?>(null) }
    val saveLauncher = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/pdf")) { uri ->
        if (uri != null && pendingPdf != null) {
            try {
                context.contentResolver.openOutputStream(uri)?.use { it.write(pendingPdf!!) }
                Toast.makeText(context, "تم حفظ ملف PDF بنجاح", Toast.LENGTH_LONG).show()
            } catch (e: Exception) {
                Toast.makeText(context, "تعذّر حفظ الملف: ${e.message}", Toast.LENGTH_LONG).show()
            }
        }
        pendingPdf = null
        busy = false
    }

    MaterialTheme(colorScheme = lightColorScheme(
        primary = Color(0xFF1769E0), secondary = Color(0xFF11B7C9),
        background = Color(0xFFF4F7FC), surface = Color.White
    )) {
        Scaffold(
            topBar = {
                CenterAlignedTopAppBar(title = {
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        TextCompat("Image to PDF", bold = true)
                        TextCompat("حوّل صورك إلى ملف PDF", small = true)
                    }
                })
            },
            containerColor = Color(0xFFF4F7FC)
        ) { padding ->
            Column(Modifier.fillMaxSize().padding(padding).padding(horizontal = 18.dp, vertical = 12.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                Card(Modifier.fillMaxWidth(), colors = CardDefaults.cardColors(containerColor = Color(0xFF152A48)), shape = RoundedCornerShape(22.dp)) {
                    Column(Modifier.padding(20.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                        Icon(Icons.Default.PictureAsPdf, null, tint = Color(0xFF64D8E7), modifier = Modifier.size(52.dp))
                        TextCompat("صورك، ملف واحد", bold = true, white = true, large = true)
                        TextCompat("اختار الصور، رتّبها، واحفظ PDF بسهولة", white = true, centered = true)
                        Spacer(Modifier.height(14.dp))
                        Button(onClick = { picker.launch("image/*") }, enabled = !busy) {
                            Icon(Icons.Default.Image, contentDescription = null)
                            Spacer(Modifier.size(8.dp))
                            Text("اختيار الصور")
                        }
                    }
                }
                Spacer(Modifier.height(12.dp))
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween) {
                    TextCompat("عدد الصور: ${items.size}", bold = true)
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        TextCompat("عمودي", small = true)
                        Switch(checked = landscape, onCheckedChange = { landscape = it })
                        TextCompat("أفقي", small = true)
                    }
                }
                if (items.isEmpty()) {
                    Spacer(Modifier.height(18.dp))
                    Card(colors = CardDefaults.cardColors(containerColor = Color.White), shape = RoundedCornerShape(18.dp)) {
                        Column(Modifier.fillMaxWidth().padding(24.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                            Icon(Icons.Default.Image, null, tint = Color.LightGray, modifier = Modifier.size(58.dp))
                            TextCompat("ما اخترت صور لسا", bold = true)
                            TextCompat("اضغط اختيار الصور لتبدأ")
                        }
                    }
                    Spacer(Modifier.weight(1f))
                } else {
                    LazyColumn(Modifier.weight(1f).fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        itemsIndexed(items, key = { _, item -> item.uri.toString() }) { index, item ->
                            ImageRow(item, index, items.size,
                                moveUp = { if (index > 0) { val moving = items.removeAt(index); items.add(index - 1, moving) } },
                                moveDown = { if (index < items.lastIndex) { val moving = items.removeAt(index); items.add(index + 1, moving) } },
                                remove = { items.remove(item) })
                        }
                    }
                }
                Spacer(Modifier.height(10.dp))
                Button(onClick = {
                    busy = true
                    try {
                        pendingPdf = createPdf(context, items.toList(), landscape)
                        if (pendingPdf != null) saveLauncher.launch("Images_${System.currentTimeMillis()}.pdf") else busy = false
                    } catch (e: Exception) {
                        busy = false
                        Toast.makeText(context, "فشل إنشاء PDF: ${e.message}", Toast.LENGTH_LONG).show()
                    }
                }, modifier = Modifier.fillMaxWidth().height(54.dp), enabled = items.isNotEmpty() && !busy) {
                    Icon(Icons.Default.PictureAsPdf, null)
                    Spacer(Modifier.size(8.dp))
                    Text(if (busy) "جاري التجهيز..." else "إنشاء وحفظ PDF", fontSize = 16.sp)
                }
            }
        }
    }
}

@Composable
private fun TextCompat(text: String, bold: Boolean = false, white: Boolean = false, small: Boolean = false, large: Boolean = false, centered: Boolean = false) {
    androidx.compose.material3.Text(
        text = text,
        fontWeight = if (bold) FontWeight.Bold else FontWeight.Normal,
        color = if (white) Color.White else Color.Unspecified,
        fontSize = when {
            large -> 21.sp
            small -> 12.sp
            else -> 14.sp
        },
        textAlign = if (centered) TextAlign.Center else TextAlign.Start
    )
}

@Composable
private fun ImageRow(item: PickedImage, index: Int, count: Int, moveUp: () -> Unit, moveDown: () -> Unit, remove: () -> Unit) {
    val context = LocalContext.current
    val bitmap = remember(item.uri) {
        try { context.contentResolver.openInputStream(item.uri)?.use { BitmapFactory.decodeStream(it) } } catch (_: Exception) { null }
    }
    Card(shape = RoundedCornerShape(16.dp), colors = CardDefaults.cardColors(containerColor = Color.White)) {
        Row(Modifier.fillMaxWidth().padding(8.dp), verticalAlignment = Alignment.CenterVertically) {
            if (bitmap != null) Image(bitmap.asImageBitmap(), null, Modifier.size(64.dp), contentScale = ContentScale.Crop)
            else Icon(Icons.Default.Image, null, Modifier.size(64.dp))
            Column(Modifier.weight(1f).padding(horizontal = 10.dp)) {
                TextCompat("الصورة ${index + 1}", bold = true)
                TextCompat(item.displayName, small = true)
            }
            Column {
                Row {
                    CompactIcon(Icons.Default.ArrowUpward, moveUp, index == 0)
                    CompactIcon(Icons.Default.ArrowDownward, moveDown, index == count - 1)
                }
                CompactIcon(Icons.Default.Delete, remove, false, Color(0xFFD94B4B))
            }
        }
    }
}

@Composable
private fun CompactIcon(icon: androidx.compose.ui.graphics.vector.ImageVector, onClick: () -> Unit, disabled: Boolean, tint: Color = Color(0xFF1769E0)) {
    IconButton(onClick = onClick, enabled = !disabled, modifier = Modifier.size(32.dp)) {
        Icon(icon, contentDescription = null, tint = if (disabled) Color.LightGray else tint, modifier = Modifier.size(18.dp))
    }
}

private fun createPdf(context: android.content.Context, images: List<PickedImage>, landscape: Boolean): ByteArray {
    val document = PdfDocument()
    val pageWidth = if (landscape) 842 else 595
    val pageHeight = if (landscape) 595 else 842
    try {
        images.forEachIndexed { index, image ->
            val bitmap = context.contentResolver.openInputStream(image.uri)?.use { BitmapFactory.decodeStream(it) }
                ?: throw IOException("Could not decode selected image #${index + 1}")
            val page = document.startPage(PdfDocument.PageInfo.Builder(pageWidth, pageHeight, index + 1).create())
            page.canvas.drawColor(android.graphics.Color.WHITE)
            val margin = 24
            val bounds = Rect(margin, margin, pageWidth - margin, pageHeight - margin)
            val scale = minOf(bounds.width().toFloat() / bitmap.width, bounds.height().toFloat() / bitmap.height)
            val drawWidth = (bitmap.width * scale).toInt()
            val drawHeight = (bitmap.height * scale).toInt()
            val left = (pageWidth - drawWidth) / 2
            val top = (pageHeight - drawHeight) / 2
            val destination = Rect(left, top, left + drawWidth, top + drawHeight)
            page.canvas.drawBitmap(bitmap, null, destination, Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG))
            document.finishPage(page)
            bitmap.recycle()
        }
        val output = java.io.ByteArrayOutputStream()
        document.writeTo(output)
        return output.toByteArray()
    } finally {
        document.close()
    }
}
