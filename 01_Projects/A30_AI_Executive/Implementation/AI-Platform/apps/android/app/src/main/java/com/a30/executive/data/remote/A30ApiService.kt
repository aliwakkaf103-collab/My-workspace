package com.a30.executive.data.remote

import retrofit2.http.Body
import retrofit2.http.DELETE
import retrofit2.http.GET
import retrofit2.http.Header
import retrofit2.http.POST
import retrofit2.http.Path
import retrofit2.http.Query

data class ResponseMeta(val request_id: String, val schema_version: String)
data class ApiEnvelope<T>(val data: T, val meta: ResponseMeta)

data class SessionCreateRequest(val email: String, val password: String, val device_id: String? = null)
data class RegisterRequest(
    val email: String,
    val password: String,
    val display_name: String,
    val tenant_name: String,
    val tenant_slug: String,
)
data class RefreshRequest(val refresh_token: String)
data class LogoutRequest(val refresh_token: String?)

data class SessionDto(
    val access_token: String,
    val refresh_token: String?,
    val expires_in: Int,
    val tenant_id: String,
    val user_id: String,
    val role: String,
)

data class ListDto<T>(val items: List<T>, val next_cursor: String?)
data class TaskCreateDto(val project_id: String, val title: String, val task_type: String = "research", val priority: Int = 2)
data class PlanRequestDto(val project_id: String, val prompt: String, val auto_create_task: Boolean = true)
data class ApprovalDecisionDto(val decision: String, val reason: String)
data class DeviceEnrollDto(val platform: String = "android", val device_name: String, val model: String, val os_version: String, val shizuku_available: Boolean)

interface A30ApiService {
    @POST("auth/session")
    suspend fun login(@Body body: SessionCreateRequest): ApiEnvelope<SessionDto>

    @POST("auth/register")
    suspend fun register(@Body body: RegisterRequest): ApiEnvelope<Map<String, Any>>

    @POST("auth/refresh")
    suspend fun refresh(@Body body: RefreshRequest): ApiEnvelope<SessionDto>

    @POST("auth/logout")
    suspend fun logout(@Body body: LogoutRequest): ApiEnvelope<Map<String, String>>

    @GET("me")
    suspend fun getMe(): ApiEnvelope<Map<String, Any>>

    @GET("projects")
    suspend fun listProjects(): ApiEnvelope<ListDto<Map<String, Any>>>

    @GET("conversations")
    suspend fun listConversations(): ApiEnvelope<ListDto<Map<String, Any>>>

    @POST("conversations")
    suspend fun createConversation(@Body body: Map<String, String>): ApiEnvelope<Map<String, Any>>

    @GET("conversations/{id}/messages")
    suspend fun listMessages(@Path("id") id: String): ApiEnvelope<ListDto<Map<String, Any>>>

    @POST("conversations/{id}/messages")
    suspend fun postMessage(@Path("id") id: String, @Body body: Map<String, Any>): ApiEnvelope<Map<String, Any>>

    @GET("tasks")
    suspend fun listTasks(): ApiEnvelope<ListDto<Map<String, Any>>>

    @POST("tasks")
    suspend fun createTask(@Header("Idempotency-Key") idempotencyKey: String, @Body body: TaskCreateDto): ApiEnvelope<Map<String, Any>>

    @POST("tasks/plan")
    suspend fun planTask(@Body body: PlanRequestDto): ApiEnvelope<Map<String, Any>>

    @POST("tasks/{id}/cancel")
    suspend fun cancelTask(@Path("id") id: String, @Body body: Map<String, String>): ApiEnvelope<Map<String, Any>>

    @GET("agents/catalog")
    suspend fun listAgentCatalog(): ApiEnvelope<ListDto<Map<String, Any>>>

    @GET("memory/search")
    suspend fun searchMemory(@Query("query") query: String? = null): ApiEnvelope<ListDto<Map<String, Any>>>

    @GET("documents")
    suspend fun listDocuments(): ApiEnvelope<ListDto<Map<String, Any>>>

    @GET("knowledge/search")
    suspend fun searchKnowledge(@Query("query") query: String): ApiEnvelope<ListDto<Map<String, Any>>>

    @GET("tools")
    suspend fun listTools(): ApiEnvelope<ListDto<Map<String, Any>>>

    @GET("approvals")
    suspend fun listApprovals(): ApiEnvelope<ListDto<Map<String, Any>>>

    @POST("approvals/{id}/decision")
    suspend fun decideApproval(@Path("id") id: String, @Body body: ApprovalDecisionDto): ApiEnvelope<Map<String, Any>>

    @GET("budgets")
    suspend fun getBudget(): ApiEnvelope<Map<String, Any>>

    @GET("notifications")
    suspend fun listNotifications(): ApiEnvelope<ListDto<Map<String, Any>>>

    @POST("notifications/{id}/read")
    suspend fun markNotificationRead(@Path("id") id: String): ApiEnvelope<Map<String, Any>>

    @GET("audit/events")
    suspend fun listAuditEvents(): ApiEnvelope<ListDto<Map<String, Any>>>

    @POST("devices/enroll")
    suspend fun enrollDevice(@Body body: DeviceEnrollDto): ApiEnvelope<Map<String, Any>>
}
