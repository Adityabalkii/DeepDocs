import json
import re
import uuid
from datetime import datetime, timezone

from app.core.database import get_db_connection
from app.services.llm_service import LLMService
from app.services.storage_service import StorageService

MAX_NODES = 14

MINDMAP_PROMPT_TEMPLATE = """You are a document intelligence assistant. Based on the document content below, build a concept map.

A starting skeleton of nodes (one per section heading) is provided. Use these exact node ids where relevant. You may add a small number of additional concept nodes for key terms/ideas within each section, but the TOTAL number of nodes (skeleton + additional) must not exceed {max_nodes}. Only add the most important additional concepts — do not add a node for every minor detail.

Return ONLY valid JSON, no markdown fences, no commentary, matching exactly this shape:
{{
  "nodes": [{{"id": "...", "label": "...", "page": 1}}],
  "edges": [{{"source": "...", "target": "...", "relation": "..."}}]
}}

Relations should be short phrases like "is a type of", "leads to", "example of", "part of". Every edge's source and target must reference a node id that exists in your nodes list.

--- STARTING NODE SKELETON ---
{skeleton}
--- END SKELETON ---

--- DOCUMENT CONTENT ---
{content}
--- END DOCUMENT CONTENT ---

JSON:"""


class MindmapService:
    """
    Builds a concept graph for a document. The initial node skeleton
    (one node per section heading) is built locally from metadata the
    parsers already extracted — no API call. One Gemini call then
    identifies key concepts and relationships, refining/extending that
    skeleton. Result is cached per document_id.
    """

    def __init__(self, storage: StorageService, llm: LLMService):
        self._storage = storage
        self._llm = llm

    def generate_mindmap(self, document_id: str) -> dict:
        cached = self._get_cached(document_id)
        if cached is not None:
            return cached

        data = self._storage.get_chunks_by_document_id(document_id)
        chunk_texts = data["documents"]
        metadatas = data["metadatas"]

        if not chunk_texts:
            raise ValueError("No content found for this document.")

        skeleton_nodes, heading_to_id = self._build_local_skeleton(metadatas)

        content = "\n\n".join(
            f"[heading: {m.get('heading') or 'General'} | page {m.get('page_number') or 1}] {t}"
            for t, m in zip(chunk_texts, metadatas)
        )
        skeleton_text = "\n".join(
            f"- id: {n['id']}, label: {n['label']}, page: {n['page']}" for n in skeleton_nodes
        )

        prompt = MINDMAP_PROMPT_TEMPLATE.format(
            skeleton=skeleton_text, content=content, max_nodes=MAX_NODES
        )
        raw_response = self._llm.generate(prompt)
        mindmap = self._parse_json_response(raw_response)
        self._validate_mindmap(mindmap)
        self._enforce_node_cap(mindmap, set(heading_to_id.values()))

        self._cache(document_id, mindmap)
        return mindmap

    def _build_local_skeleton(self, metadatas: list[dict]) -> tuple[list[dict], dict[str, str]]:
        """
        Pure-Python, no-API step: one node per unique heading already
        present in the chunk metadata (set by the parsers during
        ingestion), preserving first-seen order and page number.
        """
        heading_to_id: dict[str, str] = {}
        nodes: list[dict] = []

        for m in metadatas:
            heading = m.get("heading") or "General"
            if heading not in heading_to_id:
                node_id = f"h_{uuid.uuid4().hex[:8]}"
                heading_to_id[heading] = node_id
                nodes.append({"id": node_id, "label": heading, "page": m.get("page_number") or 1})

        return nodes, heading_to_id

    def _enforce_node_cap(self, mindmap: dict, skeleton_ids: set[str]) -> None:
        """
        Code-enforced safety net: the prompt asks the model to stay
        within MAX_NODES, but nothing guarantees it complies. Skeleton
        nodes (from real document headings) are always kept; extra
        concept nodes are trimmed if the total exceeds the cap, and
        any edges referencing a dropped node are removed too.
        """
        nodes = mindmap["nodes"]
        if len(nodes) <= MAX_NODES:
            return

        skeleton_nodes = [n for n in nodes if n["id"] in skeleton_ids]
        extra_nodes = [n for n in nodes if n["id"] not in skeleton_ids]

        remaining_slots = max(0, MAX_NODES - len(skeleton_nodes))
        kept_extra = extra_nodes[:remaining_slots]

        mindmap["nodes"] = skeleton_nodes + kept_extra
        kept_ids = {n["id"] for n in mindmap["nodes"]}
        mindmap["edges"] = [
            e for e in mindmap["edges"] if e["source"] in kept_ids and e["target"] in kept_ids
        ]

    def _parse_json_response(self, raw: str) -> dict:
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.MULTILINE)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            raise ValueError(f"Model did not return valid JSON: {e}") from e

    def _validate_mindmap(self, mindmap: dict) -> None:
        if "nodes" not in mindmap or "edges" not in mindmap:
            raise ValueError("Mindmap response missing 'nodes' or 'edges' keys.")
        node_ids = {n["id"] for n in mindmap["nodes"]}
        mindmap["edges"] = [
            e for e in mindmap["edges"] if e.get("source") in node_ids and e.get("target") in node_ids
        ]

    def _get_cached(self, document_id: str) -> dict | None:
        with get_db_connection() as conn:
            row = conn.execute(
                "SELECT content FROM mindmaps WHERE document_id = ?", (document_id,)
            ).fetchone()
        return json.loads(row["content"]) if row else None

    def _cache(self, document_id: str, mindmap: dict) -> None:
        with get_db_connection() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO mindmaps (document_id, content, created_at) VALUES (?, ?, ?)",
                (document_id, json.dumps(mindmap), datetime.now(timezone.utc).isoformat()),
            )
            conn.commit()