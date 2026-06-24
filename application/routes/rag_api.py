"""
RAG Management API — Production endpoints for managing the knowledge base.

Endpoints:
- GET  /api/rag/status   — health check
- POST /api/rag/rebuild  — hot-reload all documents
- POST /api/rag/query    — test retrieval
- POST /api/rag/toggle   — enable/disable RAG
"""

import logging
from fastapi import APIRouter, Body
from pydantic import BaseModel
from typing import Optional

from application.rag.engine import RAGEngine

logger = logging.getLogger("RAG-API")
router_rag = APIRouter(prefix="/api/rag", tags=["RAG"])


class QueryRequest(BaseModel):
    query: str
    top_k: Optional[int] = None


class ToggleRequest(BaseModel):
    enabled: Optional[bool] = None


@router_rag.get("/status")
async def rag_status():
    """Return RAG engine health information."""
    try:
        engine = RAGEngine()
        return {"status": "ok", "data": engine.status()}
    except Exception as e:
        logger.error(f"Status check failed: {e}")
        return {"status": "error", "message": str(e)}


@router_rag.post("/rebuild")
async def rag_rebuild():
    """Hot-reload: re-index all documents in the knowledge directory."""
    try:
        engine = RAGEngine()
        result = engine.rebuild()
        return {"status": "ok", "message": "Index rebuilt successfully", "data": result}
    except Exception as e:
        logger.error(f"Rebuild failed: {e}")
        return {"status": "error", "message": str(e)}


@router_rag.post("/query")
async def rag_query(request: QueryRequest):
    """Test retrieval: send a query, get back matching chunks with scores."""
    try:
        engine = RAGEngine()
        results = engine.retrieve_with_scores(request.query, top_k=request.top_k)
        return {
            "status": "ok",
            "query": request.query,
            "result_count": len(results),
            "results": results
        }
    except Exception as e:
        logger.error(f"Query failed: {e}")
        return {"status": "error", "message": str(e)}


@router_rag.post("/toggle")
async def rag_toggle(request: ToggleRequest):
    """Enable or disable RAG at runtime."""
    try:
        engine = RAGEngine()
        new_state = engine.toggle(request.enabled)
        return {
            "status": "ok",
            "enabled": new_state,
            "message": f"RAG is now {'enabled' if new_state else 'disabled'}"
        }
    except Exception as e:
        logger.error(f"Toggle failed: {e}")
        return {"status": "error", "message": str(e)}
