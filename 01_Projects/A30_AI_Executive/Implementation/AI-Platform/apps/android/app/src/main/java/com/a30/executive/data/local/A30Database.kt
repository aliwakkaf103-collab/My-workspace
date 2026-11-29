package com.a30.executive.data.local

import android.content.Context
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import androidx.room.Dao
import androidx.room.Database
import androidx.room.Entity
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.PrimaryKey
import androidx.room.Query
import androidx.room.RoomDatabase
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import javax.inject.Inject
import javax.inject.Singleton

@Entity(tableName = "cached_tasks")
data class CachedTaskEntity(
    @PrimaryKey val id: String,
    val title: String,
    val status: String,
    val taskType: String,
    val updatedAt: String,
)

@Dao
interface TaskCacheDao {
    @Query("SELECT * FROM cached_tasks ORDER BY updatedAt DESC")
    fun observeAll(): Flow<List<CachedTaskEntity>>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertAll(items: List<CachedTaskEntity>)

    @Query("DELETE FROM cached_tasks")
    suspend fun clearAll()
}

@Database(entities = [CachedTaskEntity::class], version = 1, exportSchema = false)
abstract class A30Database : RoomDatabase() {
    abstract fun taskCacheDao(): TaskCacheDao
}

private val Context.dataStore by preferencesDataStore(name = "a30_prefs")

@Singleton
class PreferencesStore @Inject constructor(
    @ApplicationContext private val context: Context,
) {
    private val KEY_LANG = stringPreferencesKey("language")
    private val KEY_THEME = stringPreferencesKey("theme")
    private val KEY_SHIZUKU_OPT_IN = booleanPreferencesKey("shizuku_opt_in")

    val language: Flow<String> = context.dataStore.data.map { it[KEY_LANG] ?: "ar" }
    val theme: Flow<String> = context.dataStore.data.map { it[KEY_THEME] ?: "dark" }
    val shizukuOptIn: Flow<Boolean> = context.dataStore.data.map { it[KEY_SHIZUKU_OPT_IN] ?: false }

    suspend fun setLanguage(lang: String) {
        context.dataStore.edit { it[KEY_LANG] = if (lang == "en") "en" else "ar" }
    }

    suspend fun setTheme(theme: String) {
        context.dataStore.edit { it[KEY_THEME] = if (theme == "light") "light" else "dark" }
    }

    suspend fun setShizukuOptIn(enabled: Boolean) {
        context.dataStore.edit { it[KEY_SHIZUKU_OPT_IN] = enabled }
    }
}
