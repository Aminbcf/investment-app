"""Local persistent Vector Database powered by Qdrant + hybrid financial embeddings."""

from __future__ import annotations

import atexit
import hashlib
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

import numpy as np
from pydantic import BaseModel, Field
from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels
from sklearn.feature_extraction.text import HashingVectorizer

from investment_agent.rag.seed_data import SEED_DOCUMENTS

DocCategory = Literal["instruction", "knowledge", "decision_memory"]

VECTOR_DIM = 512
COLLECTION_NAME = "financial_knowledge_v1"

# Domain synonym expansion so short queries bridge terminology gaps locally
FINANCIAL_SYNONYM_MAP: dict[str, str] = {
    "fed": "federal reserve fomc monetary policy interest rates powell central bank",
    "fomc": "federal reserve interest rates rate cut rate hike monetary policy",
    "rate": "interest rates yield treasury bond duration fomc",
    "inflation": "cpi pce stagflation real yields purchasing power commodities gold",
    "cpi": "inflation consumer prices real yields tips gold",
    "gold": "gld iau bullion precious metals safe haven real yields inflation hedge",
    "gld": "gold bullion precious metals safe haven hedge",
    "oil": "crude energy wti brent opec dbc uso commodities supply shock",
    "dbc": "commodities energy oil metals inflation shield",
    "bond": "treasury yields ief tlt sgov fixed income duration",
    "treasury": "bonds yields ief tlt sgov yield curve 10y 2y",
    "sgov": "t-bills short treasury cash reserve dry powder liquidity",
    "ief": "intermediate treasury bond duration rate cuts",
    "voo": "s&p 500 equities stocks us large cap spy ese.pa cw8.pa",
    "cw8": "msci world pea amundi global stocks etf eur france",
    "ese": "s&p 500 pea bnp easy stocks etf eur france",
    "pea": "plan epargne actions france tax wrapper cw8.pa ese.pa csh2.pa",
    "cto": "compte titres ordinaire france flat tax pfu 4gld.de gold",
    "livret": "livret a ldds france tax free emergency savings cash",
    "ecb": "european central bank bce euro interest rates inflation lagarde",
    "spy": "s&p 500 voo equities stocks market",
    "qqq": "nasdaq technology growth stocks ai equities",
    "usd": "dollar dxy forex currency eurusd fx",
    "forex": "currency fx usd dxy eurusd exchange rate",
    "budget": "allocation sizing sleeves reserve capital cash",
    "timing": "entry dca tranches rsi sma pullback buy window",
    "recession": "drawdown yield curve unemployment credit spreads defensive",
}

_CLIENT_CACHE: dict[str, QdrantClient] = {}


def _get_qdrant_client(path: Path) -> QdrantClient:
    resolved = str(path.resolve())
    if resolved not in _CLIENT_CACHE:
        path.mkdir(parents=True, exist_ok=True)
        _CLIENT_CACHE[resolved] = QdrantClient(path=resolved)
    return _CLIENT_CACHE[resolved]


@atexit.register
def _close_all_qdrant_clients() -> None:
    for client in list(_CLIENT_CACHE.values()):
        try:
            client.close()
        except Exception:
            pass
    _CLIENT_CACHE.clear()


class VectorDocumentHit(BaseModel):
    """Single retrieved chunk/document from the Local Vector DB."""

    doc_id: str
    chunk_id: str
    title: str
    category: str
    asset_class: str = "all"
    tags: list[str] = Field(default_factory=list)
    content: str
    score: float
    created_at: str = ""


class FinancialHybridEmbedder:
    """Fast deterministic local vectorizer combining word/subword hashing & financial concepts."""

    def __init__(self, dim: int = VECTOR_DIM) -> None:
        self.dim = dim
        self._word_vec = HashingVectorizer(
            n_features=dim,
            ngram_range=(1, 2),
            alternate_sign=True,
            norm=None,
            lowercase=True,
            stop_words="english",
        )
        self._char_vec = HashingVectorizer(
            n_features=dim,
            analyzer="char_wb",
            ngram_range=(3, 5),
            alternate_sign=True,
            norm=None,
            lowercase=True,
        )

    @staticmethod
    def expand_financial_terms(text: str) -> str:
        tokens = re.findall(r"[a-zA-Z0-9_&-]+", text.lower())
        expansions: list[str] = []
        seen: set[str] = set()
        for tok in tokens:
            if tok in FINANCIAL_SYNONYM_MAP and tok not in seen:
                expansions.append(FINANCIAL_SYNONYM_MAP[tok])
                seen.add(tok)
        if not expansions:
            return text
        return f"{text}\n" + " ".join(expansions)

    def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        expanded = [self.expand_financial_terms(t) for t in texts]
        w_mat = self._word_vec.transform(expanded).toarray().astype(np.float32)
        c_mat = self._char_vec.transform(texts).toarray().astype(np.float32)
        combined = (0.75 * w_mat) + (0.25 * c_mat)
        norms = np.linalg.norm(combined, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        normalized = combined / norms
        return normalized.tolist()

    def embed_one(self, text: str) -> list[float]:
        return self.embed([text])[0]


def chunk_text(text: str, max_chars: int = 1100, overlap: int = 150) -> list[str]:
    """Split long financial documents into overlapping semantic chunks."""
    cleaned = text.strip()
    if not cleaned:
        return []
    if len(cleaned) <= max_chars:
        return [cleaned]

    paragraphs = [p.strip() for p in re.split(r"\n{2,}", cleaned) if p.strip()]
    chunks: list[str] = []
    current = ""
    for para in paragraphs:
        if len(current) + len(para) + 2 <= max_chars:
            current = f"{current}\n\n{para}".strip() if current else para
        else:
            if current:
                chunks.append(current)
            if len(para) <= max_chars:
                current = para
            else:
                # Hard-slice overly long single paragraphs
                step = max(200, max_chars - overlap)
                for idx in range(0, len(para), step):
                    chunks.append(para[idx : idx + max_chars])
                current = ""
    if current:
        chunks.append(current)
    return chunks


class LocalVectorStore:
    """Persistent local Vector DB storing investment instructions and financial text data."""

    def __init__(self, storage_path: Path, auto_seed: bool = True) -> None:
        self.storage_path = storage_path
        self.client = _get_qdrant_client(storage_path)
        self.embedder = FinancialHybridEmbedder(dim=VECTOR_DIM)
        self._ensure_collection()
        if auto_seed:
            self.seed_if_empty()

    def _ensure_collection(self) -> None:
        existing = {c.name for c in self.client.get_collections().collections}
        if COLLECTION_NAME not in existing:
            self.client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=qmodels.VectorParams(
                    size=VECTOR_DIM,
                    distance=qmodels.Distance.COSINE,
                ),
            )

    def count_points(self) -> int:
        return int(self.client.count(collection_name=COLLECTION_NAME, exact=True).count)

    def seed_if_empty(self) -> int:
        """Populate starter investment instructions and macro/finance knowledge if missing."""
        existing_ids = {d["doc_id"] for d in self.list_documents()} if self.count_points() > 0 else set()
        seeded = 0
        for doc in SEED_DOCUMENTS:
            if doc["doc_id"] in existing_ids:
                continue
            self.upsert_document(
                title=doc["title"],
                content=doc["content"],
                category=doc["category"],
                asset_class=doc.get("asset_class", "all"),
                tags=doc.get("tags", []),
                doc_id=doc["doc_id"],
            )
            seeded += 1
        return seeded

    @staticmethod
    def _point_uuid(doc_id: str, chunk_index: int) -> str:
        digest = hashlib.sha256(f"{doc_id}::chunk::{chunk_index}".encode("utf-8")).hexdigest()
        return str(uuid.UUID(digest[:32]))

    def upsert_document(
        self,
        title: str,
        content: str,
        category: DocCategory = "knowledge",
        asset_class: str = "all",
        tags: list[str] | None = None,
        doc_id: str | None = None,
    ) -> dict[str, Any]:
        """Chunk, embed, and store a document in the local Qdrant Vector DB."""
        resolved_doc_id = doc_id or f"doc-{uuid.uuid4().hex[:10]}"
        # Remove existing chunks for this doc_id before re-inserting
        self.delete_document(resolved_doc_id)

        chunks = chunk_text(content)
        if not chunks:
            raise ValueError("Document content cannot be empty.")

        clean_tags = [t.strip().lower() for t in (tags or []) if t.strip()]
        now_iso = datetime.now(timezone.utc).isoformat()
        texts_to_embed = [
            f"{title} ({category}, {asset_class}) [{' '.join(clean_tags)}]\n{chunk}"
            for chunk in chunks
        ]
        vectors = self.embedder.embed(texts_to_embed)

        points: list[qmodels.PointStruct] = []
        for idx, (chunk_str, vec) in enumerate(zip(chunks, vectors)):
            pt_id = self._point_uuid(resolved_doc_id, idx)
            points.append(
                qmodels.PointStruct(
                    id=pt_id,
                    vector=vec,
                    payload={
                        "doc_id": resolved_doc_id,
                        "chunk_index": idx,
                        "chunk_count": len(chunks),
                        "title": title.strip(),
                        "category": category,
                        "asset_class": asset_class,
                        "tags": clean_tags,
                        "content": chunk_str,
                        "created_at": now_iso,
                    },
                )
            )

        self.client.upsert(collection_name=COLLECTION_NAME, points=points)
        return {
            "doc_id": resolved_doc_id,
            "title": title.strip(),
            "category": category,
            "asset_class": asset_class,
            "chunks_stored": len(points),
            "created_at": now_iso,
        }

    def delete_document(self, doc_id: str) -> None:
        """Delete all vector chunks belonging to `doc_id`."""
        self.client.delete(
            collection_name=COLLECTION_NAME,
            points_selector=qmodels.FilterSelector(
                filter=qmodels.Filter(
                    must=[
                        qmodels.FieldCondition(
                            key="doc_id",
                            match=qmodels.MatchValue(value=doc_id),
                        )
                    ]
                )
            ),
        )

    def delete_by_category(self, category: DocCategory) -> None:
        """Delete all stored chunks in a category (e.g. clearing `decision_memory` on fresh reset)."""
        self.client.delete(
            collection_name=COLLECTION_NAME,
            points_selector=qmodels.FilterSelector(
                filter=qmodels.Filter(
                    must=[
                        qmodels.FieldCondition(
                            key="category",
                            match=qmodels.MatchValue(value=category),
                        )
                    ]
                )
            ),
        )

    def search(
        self,
        query: str,
        top_k: int = 5,
        category: DocCategory | None = None,
        asset_class: str | None = None,
    ) -> list[VectorDocumentHit]:
        """Semantic + lexical hybrid search over the local Qdrant Vector DB."""
        if not query.strip() or self.count_points() == 0:
            return []

        must_conditions: list[qmodels.Condition] = []
        if category:
            must_conditions.append(
                qmodels.FieldCondition(
                    key="category",
                    match=qmodels.MatchValue(value=category),
                )
            )
        if asset_class and asset_class != "all":
            must_conditions.append(
                qmodels.Filter(
                    should=[
                        qmodels.FieldCondition(
                            key="asset_class",
                            match=qmodels.MatchValue(value=asset_class),
                        ),
                        qmodels.FieldCondition(
                            key="asset_class",
                            match=qmodels.MatchValue(value="all"),
                        ),
                    ]
                )
            )

        q_filter = qmodels.Filter(must=must_conditions) if must_conditions else None
        q_vec = self.embedder.embed_one(query)

        response = self.client.query_points(
            collection_name=COLLECTION_NAME,
            query=q_vec,
            query_filter=q_filter,
            limit=max(top_k * 2, 10),
            with_payload=True,
        )

        query_terms = {
            t for t in re.findall(r"[a-zA-Z0-9]{3,}", query.lower())
        }
        hits: list[VectorDocumentHit] = []
        for pt in response.points:
            payload = pt.payload or {}
            doc_text = f"{payload.get('title', '')} {' '.join(payload.get('tags', []))} {payload.get('content', '')}".lower()
            overlap = (
                sum(1 for term in query_terms if term in doc_text) / max(len(query_terms), 1)
                if query_terms
                else 0.0
            )
            blended_score = round(float(pt.score) * 0.8 + overlap * 0.2, 4)
            hits.append(
                VectorDocumentHit(
                    doc_id=str(payload.get("doc_id", pt.id)),
                    chunk_id=str(pt.id),
                    title=str(payload.get("title", "Untitled")),
                    category=str(payload.get("category", "knowledge")),
                    asset_class=str(payload.get("asset_class", "all")),
                    tags=list(payload.get("tags") or []),
                    content=str(payload.get("content", "")),
                    score=blended_score,
                    created_at=str(payload.get("created_at", "")),
                )
            )

        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:top_k]

    def retrieve_agent_context(
        self,
        catalyst_query: str,
        top_instructions: int = 4,
        top_knowledge: int = 4,
    ) -> dict[str, list[VectorDocumentHit]]:
        """Retrieve both personal investment instructions and financial knowledge for a run."""
        instructions = self.search(
            query=f"investment rules sizing budget timing rss {catalyst_query}",
            top_k=top_instructions,
            category="instruction",
        )
        knowledge = self.search(
            query=catalyst_query,
            top_k=top_knowledge,
            category="knowledge",
        )
        return {
            "instructions": instructions,
            "knowledge": knowledge,
        }

    def list_documents(self, category: str | None = None) -> list[dict[str, Any]]:
        """Return all stored documents grouped by `doc_id`."""
        q_filter = None
        if category:
            q_filter = qmodels.Filter(
                must=[
                    qmodels.FieldCondition(
                        key="category",
                        match=qmodels.MatchValue(value=category),
                    )
                ]
            )
        points, _ = self.client.scroll(
            collection_name=COLLECTION_NAME,
            scroll_filter=q_filter,
            limit=1000,
            with_payload=True,
            with_vectors=False,
        )
        grouped: dict[str, dict[str, Any]] = {}
        for pt in points:
            p = pt.payload or {}
            doc_id = str(p.get("doc_id", pt.id))
            idx = int(p.get("chunk_index", 0))
            if doc_id not in grouped:
                grouped[doc_id] = {
                    "doc_id": doc_id,
                    "title": p.get("title", "Untitled"),
                    "category": p.get("category", "knowledge"),
                    "asset_class": p.get("asset_class", "all"),
                    "tags": p.get("tags", []),
                    "created_at": p.get("created_at", ""),
                    "_chunks": [],
                }
            grouped[doc_id]["_chunks"].append((idx, str(p.get("content", ""))))

        docs: list[dict[str, Any]] = []
        for doc in grouped.values():
            ordered_chunks = [c for _, c in sorted(doc.pop("_chunks"), key=lambda x: x[0])]
            doc["chunk_count"] = len(ordered_chunks)
            doc["content"] = "\n\n".join(ordered_chunks)
            docs.append(doc)

        docs.sort(key=lambda d: (d["category"], d["title"]))
        return docs
