from __future__ import annotations

import hashlib
import math
import os
from dataclasses import dataclass
from typing import Protocol

import httpx


@dataclass(frozen=True)
class EmbeddingResult:
    vector: list[float]
    model: str
    dimensions: int
    tokens_used: int = 0


class EmbeddingProvider(Protocol):
    model_name: str
    dimensions: int

    def embed_text(self, text: str) -> EmbeddingResult: ...


class OpenAIEmbeddingProvider:
    """Real OpenAI Embeddings adapter (requires OPENAI_API_KEY)."""

    def __init__(self, api_key: str, model: str = "text-embedding-3-small", dimensions: int = 1536) -> None:
        self.api_key = api_key
        self.model_name = model
        self.dimensions = dimensions

    def embed_text(self, text: str) -> EmbeddingResult:
        with httpx.Client(timeout=20.0) as client:
            resp = client.post(
                "https://api.openai.com/v1/embeddings",
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json={"model": self.model_name, "input": text, "dimensions": self.dimensions},
            )
            resp.raise_for_status()
            payload = resp.json()
        vec = [float(x) for x in payload["data"][0]["embedding"]]
        tokens = int(payload.get("usage", {}).get("total_tokens", 0))
        return EmbeddingResult(vector=vec, model=self.model_name, dimensions=len(vec), tokens_used=tokens)


class GeminiEmbeddingProvider:
    """Real Google Gemini Embeddings adapter (requires GEMINI_API_KEY)."""

    def __init__(self, api_key: str, model: str = "gemini-embedding-001", dimensions: int = 1536) -> None:
        self.api_key = api_key
        self.model_name = model
        self.dimensions = dimensions

    def embed_text(self, text: str) -> EmbeddingResult:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:embedContent?key={self.api_key}"
        with httpx.Client(timeout=20.0) as client:
            resp = client.post(
                url,
                json={"model": f"models/{self.model_name}", "content": {"parts": [{"text": text}]}, "outputDimensionality": self.dimensions},
            )
            resp.raise_for_status()
            payload = resp.json()
        vec = [float(x) for x in payload["embedding"]["values"]]
        return EmbeddingResult(vector=vec, model=self.model_name, dimensions=len(vec), tokens_used=max(1, len(text.split())))

    def embed_texts(self, texts: list[str]) -> list[EmbeddingResult]:
        """Embed many texts with batchEmbedContents: one request per 100 texts.

        Document indexing embeds dozens of chunks; one call per chunk blows the
        free-tier per-minute quota and the proxy timeout. Batching keeps a whole
        document within a couple of requests.
        """
        if not texts:
            return []
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:batchEmbedContents?key={self.api_key}"
        out: list[EmbeddingResult] = []
        with httpx.Client(timeout=60.0) as client:
            for start in range(0, len(texts), 100):
                group = texts[start : start + 100]
                body = {
                    "requests": [
                        {"model": f"models/{self.model_name}", "content": {"parts": [{"text": t}]}, "outputDimensionality": self.dimensions}
                        for t in group
                    ]
                }
                resp = client.post(url, json=body)
                if resp.status_code == 429:
                    import time

                    time.sleep(20)
                    resp = client.post(url, json=body)
                resp.raise_for_status()
                embeddings = resp.json().get("embeddings", [])
                if len(embeddings) != len(group):
                    raise RuntimeError(f"batchEmbedContents returned {len(embeddings)} vectors for {len(group)} texts")
                for t, e in zip(group, embeddings):
                    vec = [float(x) for x in e["values"]]
                    out.append(EmbeddingResult(vector=vec, model=self.model_name, dimensions=len(vec), tokens_used=max(1, len(t.split()))))
        return out


class DeterministicDevEmbeddingProvider:
    """Local dev/test-only deterministic embedding generator. Forbidden in production."""

    def __init__(self, dimensions: int = 64) -> None:
        self.model_name = "dev-deterministic-hash-v1"
        self.dimensions = dimensions

    def embed_text(self, text: str) -> EmbeddingResult:
        vec = [0.0] * self.dimensions
        for token in text.lower().split():
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            idx = int.from_bytes(digest[:2], "big") % self.dimensions
            sign = 1.0 if digest[2] % 2 == 0 else -1.0
            vec[idx] += sign
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        normalized = [round(v / norm, 6) for v in vec]
        return EmbeddingResult(vector=normalized, model=self.model_name, dimensions=self.dimensions, tokens_used=len(text.split()))


def get_embedding_provider() -> EmbeddingProvider:
    app_env = os.getenv("APP_ENV", "development").lower()
    provider_name = os.getenv("EMBEDDING_PROVIDER", os.getenv("MODEL_PROVIDER", "dev")).lower()
    dim = int(os.getenv("EMBEDDING_DIMENSIONS", "1536"))

    if provider_name == "openai":
        key = os.getenv("OPENAI_API_KEY", "")
        if not key:
            raise RuntimeError("OPENAI_API_KEY is required when EMBEDDING_PROVIDER=openai.")
        return OpenAIEmbeddingProvider(api_key=key, dimensions=dim)

    if provider_name == "gemini":
        key = os.getenv("GEMINI_API_KEY", "")
        if not key:
            raise RuntimeError("GEMINI_API_KEY is required when EMBEDDING_PROVIDER=gemini.")
        model = os.getenv("EMBEDDING_MODEL", "").strip() or None
        return GeminiEmbeddingProvider(api_key=key, dimensions=dim, **({"model": model} if model else {}))

    if app_env in {"production", "staging"}:
        raise RuntimeError("A real EmbeddingProvider (openai or gemini) is mandatory in staging/production.")

    return DeterministicDevEmbeddingProvider(dimensions=int(os.getenv("DEV_EMBEDDING_DIMENSIONS", "64")))


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)
