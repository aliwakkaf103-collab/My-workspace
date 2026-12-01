from __future__ import annotations

import json
from typing import Any

from app.db import DBConnection
from app.helpers import parse_json_field
from providers.embeddings import EmbeddingProvider, cosine_similarity, get_embedding_provider


def hybrid_knowledge_search(
    conn: DBConnection,
    *,
    tenant_id: str,
    query: str,
    project_id: str | None = None,
    document_id: str | None = None,
    category: str | None = None,
    owner_user_id: str | None = None,
    memory_owner_user_id: str | None = None,
    excluded_memory_sensitivities: tuple[str, ...] = ("restricted",),
    limit: int = 20,
    embedding_provider: EmbeddingProvider | None = None,
    use_embeddings: bool = True,
) -> list[dict[str, Any]]:
    """Hybrid semantic (vector) + keyword search across documents and active memories.

    Set use_embeddings=False for bounded, local keyword retrieval where invoking an
    external embedding provider is not authorized or budgeted. Restricted memories are
    excluded by default from retrieval; callers must explicitly opt in to include them.
    """
    q_vec: list[float] = []
    if use_embeddings and query.strip():
        provider = embedding_provider or get_embedding_provider()
        q_vec = provider.embed_text(query).vector
    q_terms = [t.lower() for t in query.split() if t.strip()]

    results: list[dict[str, Any]] = []

    # 1. Search indexed document chunks (exclude deleted documents)
    doc_sql = """
        SELECT dc.id, dc.document_id, dc.chunk_index, dc.content, dc.embedding, dc.page_number, dc.section_title,
               d.filename, d.project_id, d.created_at
        FROM document_chunks dc
        JOIN documents d ON d.id = dc.document_id
        WHERE dc.tenant_id = ? AND d.status = 'indexed'
    """
    doc_params: list[Any] = [tenant_id]
    if project_id:
        doc_sql += " AND d.project_id = ?"
        doc_params.append(project_id)
    if document_id:
        doc_sql += " AND dc.document_id = ?"
        doc_params.append(document_id)
    if owner_user_id:
        doc_sql += " AND d.owner_id = ?"
        doc_params.append(owner_user_id)

    for row in conn.execute(doc_sql, doc_params).fetchall():
        content = str(row["content"])
        kw_hits = sum(1 for t in q_terms if t in content.lower())
        kw_score = (kw_hits / len(q_terms)) if q_terms else 0.0

        emb_raw = row["embedding"]
        vec = parse_json_field(emb_raw, default=[]) if isinstance(emb_raw, str) else (list(emb_raw) if emb_raw else [])
        vec_score = max(0.0, cosine_similarity(q_vec, vec)) if q_vec and vec else 0.0

        score = round(0.65 * vec_score + 0.35 * kw_score, 4)
        if not query.strip() or kw_hits > 0 or vec_score > 0.15:
            results.append(
                {
                    "source_type": "document_chunk",
                    "id": str(row["id"]),
                    "document_id": str(row["document_id"]),
                    "filename": row["filename"],
                    "page_number": row["page_number"],
                    "section_title": row["section_title"],
                    "snippet": content[:320],
                    "score": score,
                    "untrusted_content": True,
                    "created_at": str(row["created_at"]),
                }
            )

    # 2. Search active memories (never return deleted/rejected/superseded)
    if not document_id:
        mem_sql = """
            SELECT id, project_id, owner_user_id, subject, memory_type, category, content, source, confidence, embedding, created_at
            FROM memory_items
            WHERE tenant_id = ? AND status = 'active'
        """
        mem_params: list[Any] = [tenant_id]
        if project_id:
            mem_sql += " AND project_id = ?"
            mem_params.append(project_id)
        if category:
            mem_sql += " AND category = ?"
            mem_params.append(category)
        memory_owner = memory_owner_user_id if memory_owner_user_id is not None else owner_user_id
        if memory_owner:
            mem_sql += " AND (owner_user_id = ? OR owner_user_id IS NULL)"
            mem_params.append(memory_owner)
        excluded = tuple(value.strip().lower() for value in excluded_memory_sensitivities if value.strip())
        if excluded:
            placeholders = ",".join("?" for _ in excluded)
            mem_sql += f" AND LOWER(sensitivity) NOT IN ({placeholders})"
            mem_params.extend(excluded)

        for row in conn.execute(mem_sql, mem_params).fetchall():
            content = str(row["content"])
            kw_hits = sum(1 for t in q_terms if t in content.lower() or t in str(row["subject"]).lower())
            kw_score = (kw_hits / len(q_terms)) if q_terms else 0.0

            emb_raw = row["embedding"]
            vec = parse_json_field(emb_raw, default=[]) if isinstance(emb_raw, str) else (list(emb_raw) if emb_raw else [])
            vec_score = max(0.0, cosine_similarity(q_vec, vec)) if q_vec and vec else 0.0

            score = round(0.6 * vec_score + 0.4 * kw_score, 4)
            if not query.strip() or kw_hits > 0 or vec_score > 0.15:
                results.append(
                    {
                        "source_type": "memory",
                        "id": str(row["id"]),
                        "subject": row["subject"],
                        "category": row["category"],
                        "source": row["source"],
                        "confidence": float(row["confidence"]),
                        "snippet": content[:320],
                        "score": score,
                        "untrusted_content": True,
                        "created_at": str(row["created_at"]),
                    }
                )

    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:limit]
