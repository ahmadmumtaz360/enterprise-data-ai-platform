"""Offline, reproducible lexical embeddings and incremental Qdrant indexing."""

import hashlib
import math
import re
import uuid
from pathlib import Path

from qdrant_client import QdrantClient, models

COLLECTION = "quality_runbooks"
DIMENSIONS = 256


def embed(text: str) -> list[float]:
    vector = [0.0] * DIMENSIONS
    for token in re.findall(r"[a-z0-9]+", text.lower()):
        digest = hashlib.sha256(token.encode()).digest()
        vector[int.from_bytes(digest[:4], "big") % DIMENSIONS] += 1 if digest[4] % 2 else -1
    norm = math.sqrt(sum(v * v for v in vector)) or 1
    return [v / norm for v in vector]


class KnowledgeBase:
    def __init__(self, path: str | None = None, url: str | None = None):
        self.client = QdrantClient(url=url) if url else QdrantClient(path=path or ":memory:")
        if not self.client.collection_exists(COLLECTION):
            self.client.create_collection(
                COLLECTION,
                vectors_config=models.VectorParams(
                    size=DIMENSIONS, distance=models.Distance.COSINE
                ),
            )

    def index(self, folder: Path) -> dict:
        live = set()
        changed = 0
        for file in sorted(folder.glob("*.md")):
            content = file.read_text(encoding="utf-8")
            # Bounded paragraph chunks retain source IDs and avoid oversized provider input.
            for number, start in enumerate(range(0, len(content), 1800)):
                chunk = content[start : start + 1800]
                identifier = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{file.name}:{number}"))
                live.add(identifier)
                digest = hashlib.sha256(chunk.encode()).hexdigest()
                old = self.client.retrieve(COLLECTION, [identifier])
                if old and old[0].payload.get("sha256") == digest:
                    continue
                self.client.upsert(
                    COLLECTION,
                    [
                        models.PointStruct(
                            id=identifier,
                            vector=embed(chunk),
                            payload={"source": file.name, "text": chunk, "sha256": digest},
                        )
                    ],
                )
                changed += 1
        stale = []
        offset = None
        while True:
            points, offset = self.client.scroll(
                COLLECTION, limit=256, offset=offset, with_payload=False
            )
            stale.extend(p.id for p in points if str(p.id) not in live)
            if offset is None:
                break
        if stale:
            self.client.delete(COLLECTION, models.PointIdsList(points=stale))
        return {"updated_chunks": changed, "deleted_chunks": len(stale), "total_chunks": len(live)}

    def retrieve(self, question: str, limit: int = 3) -> list[dict]:
        result = self.client.query_points(
            COLLECTION, query=embed(question), limit=limit, score_threshold=0.12
        )
        return [
            {"source": p.payload["source"], "text": p.payload["text"], "score": p.score}
            for p in result.points
        ]

    def answer(self, question: str) -> dict:
        evidence = self.retrieve(question)
        return {
            "mode": "local-extractive",
            "answer": "\n\n".join(p["text"] for p in evidence)
            if evidence
            else "No matching runbook evidence. Ask about amounts, duplicates, or timestamps.",
            "sources": [p["source"] for p in evidence],
            "input_tokens": 0,
            "output_tokens": 0,
            "provider_cost_usd": 0,
        }

    def close(self):
        self.client.close()
