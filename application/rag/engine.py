"""
Production-Ready RAG Engine for TCM Tongue Diagnosis.

Features:
- Section-aware chunking with metadata
- Relevance score filtering
- Multi-document loading from knowledge directory
- Hot-reload without restart
- Thread-safe singleton
- Structured logging
"""

import os
import re
import logging
import threading
import time
from pathlib import Path

import chromadb
import networkx as nx
import json

logger = logging.getLogger("RAG")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter(
        "[%(asctime)s] [%(name)s] %(levelname)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    ))
    logger.addHandler(handler)


class RAGEngine:
    """Thread-safe singleton RAG engine backed by ChromaDB."""

    _instance = None
    _lock = threading.Lock()

    def __new__(cls, *args, **kwargs):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self, kb_dir=None, db_dir=None, chunk_size=600,
                 chunk_overlap=100, top_k=5, score_threshold=1.5):
        if self._initialized:
            return

        # Import settings with fallback defaults
        try:
            from application.config import settings
            self.kb_dir = kb_dir or settings.RAG_KB_DIR
            self.db_dir = db_dir or settings.RAG_DB_DIR
            self.chunk_size = chunk_size or settings.RAG_CHUNK_SIZE
            self.chunk_overlap = chunk_overlap or settings.RAG_CHUNK_OVERLAP
            self.top_k = top_k or settings.RAG_TOP_K
            self.score_threshold = score_threshold or settings.RAG_SCORE_THRESHOLD
            self.enabled = settings.RAG_ENABLED
        except Exception:
            self.kb_dir = kb_dir or "application/rag/knowledge"
            self.db_dir = db_dir or "application/rag/db"
            self.chunk_size = chunk_size
            self.chunk_overlap = chunk_overlap
            self.top_k = top_k
            self.score_threshold = score_threshold
            self.enabled = True

        self.client = None
        self.collection = None
        self.graph = None
        self.last_rebuild = None
        self.document_sources = []
        self._build_lock = threading.Lock()

        self._initialize()
        self._initialized = True

    # ------------------------------------------------------------------
    # Initialization
    # ------------------------------------------------------------------

    def _initialize(self):
        """Load or build the vector store and knowledge graph."""
        try:
            # 1. Load GraphRAG (Knowledge Graph)
            graph_path = Path(self.db_dir) / "tcm_graph.json"
            if graph_path.exists():
                try:
                    with open(graph_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    self.graph = nx.node_link_graph(data)
                    logger.info(f"Loaded TCM Knowledge Graph: {self.graph.number_of_nodes()} nodes")
                except Exception as e:
                    logger.error(f"Failed to load TCM Knowledge Graph: {e}")
            else:
                logger.warning(f"TCM Knowledge Graph not found at {graph_path}. Run build_graph.py.")

            # 2. Load Vector RAG
            self.client = chromadb.PersistentClient(path=self.db_dir)

            # Try to load existing collection
            try:
                self.collection = self.client.get_collection("tcm_knowledge")
                count = self.collection.count()
                if count > 0:
                    logger.info(f"Loaded existing vector store: {count} chunks")
                    self._scan_sources()
                    return
            except Exception:
                pass

            # Build from scratch
            self._build_index()

        except Exception as e:
            logger.error(f"Initialization failed: {e}", exc_info=True)
            self.collection = None

    def _scan_sources(self):
        """Scan knowledge directory for source files."""
        kb_path = Path(self.kb_dir)
        if kb_path.exists():
            self.document_sources = [
                f.name for f in kb_path.iterdir()
                if f.suffix in (".txt", ".md", ".jsonl") and f.is_file()
            ]

    # ------------------------------------------------------------------
    # Indexing
    # ------------------------------------------------------------------

    def _build_index(self):
        """Build the vector index from all documents in kb_dir."""
        import json
        kb_path = Path(self.kb_dir)
        if not kb_path.exists():
            logger.warning(f"Knowledge directory not found: {self.kb_dir}")
            return

        files = [f for f in kb_path.iterdir()
                 if f.suffix in (".txt", ".md", ".jsonl") and f.is_file()]

        if not files:
            logger.warning(f"No .txt, .md, or .jsonl files in {self.kb_dir}")
            return

        logger.info(f"Building index from {len(files)} document(s)...")

        all_chunks = []
        all_ids = []
        all_metadatas = []
        chunk_idx = 0

        for file_path in sorted(files):
            if file_path.suffix == ".jsonl":
                with open(file_path, "r", encoding="utf-8") as f:
                    for line in f:
                        if not line.strip():
                            continue
                        try:
                            data = json.loads(line)
                            all_chunks.append(data.get("text", ""))
                            all_ids.append(data.get("chunk_id", f"doc_{chunk_idx}"))
                            all_metadatas.append(data.get("metadata", {"source": file_path.name}))
                            chunk_idx += 1
                        except Exception as e:
                            logger.error(f"Error parsing JSONL line: {e}")
            else:
                try:
                    text = file_path.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    try:
                        text = file_path.read_text(encoding="gb18030")
                    except UnicodeDecodeError:
                        try:
                            text = file_path.read_text(encoding="gbk")
                        except UnicodeDecodeError:
                            # Final fallback: ignore undecodable characters
                            text = file_path.read_text(encoding="utf-8", errors="ignore")
                
                sections = self._split_into_sections(text)
    
                for section_title, section_body in sections:
                    paragraphs = self._split_into_paragraphs(section_body)
    
                    for para in paragraphs:
                        sub_chunks = self._chunk_paragraph(para)
                        for chunk_text in sub_chunks:
                            if len(chunk_text.strip()) < 20:
                                continue  # Skip trivially small chunks
    
                            all_chunks.append(chunk_text.strip())
                            all_ids.append(f"doc_{chunk_idx}")
                            all_metadatas.append({
                                "source": file_path.name,
                                "section": section_title,
                                "chunk_index": chunk_idx,
                            })
                            chunk_idx += 1

        if not all_chunks:
            logger.warning("No chunks produced from documents")
            return

        # Create / recreate collection
        try:
            self.client.delete_collection("tcm_knowledge")
        except Exception:
            pass

        self.collection = self.client.create_collection(
            name="tcm_knowledge",
            metadata={"hnsw:space": "cosine"}  # Cosine similarity
        )

        # ChromaDB has a batch limit; insert in batches of 5000 for speed
        batch_size = 5000
        total_batches = (len(all_chunks) + batch_size - 1) // batch_size
        logger.info(f"Starting ChromaDB insertion: {len(all_chunks)} chunks in {total_batches} batches of size {batch_size}")
        
        for i in range(0, len(all_chunks), batch_size):
            end = min(i + batch_size, len(all_chunks))
            try:
                self.collection.add(
                    documents=all_chunks[i:end],
                    ids=all_ids[i:end],
                    metadatas=all_metadatas[i:end],
                )
                logger.info(f"Inserted batch {i//batch_size + 1}/{total_batches}")
            except Exception as e:
                logger.error(f"Failed inserting batch {i//batch_size + 1}: {e}")

        self.last_rebuild = time.strftime("%Y-%m-%d %H:%M:%S")
        self.document_sources = [f.name for f in files]
        logger.info(
            f"Index built: {len(all_chunks)} chunks from "
            f"{len(files)} file(s) | last_rebuild={self.last_rebuild}"
        )

    # ------------------------------------------------------------------
    # Text Splitting
    # ------------------------------------------------------------------

    def _split_into_sections(self, text):
        """Split text by SECTION headers (=== underlines or SECTION N: headers)."""
        # Pattern: lines like "SECTION 1: ..." or lines followed by "==="
        section_pattern = re.compile(
            r"^(SECTION\s+\d+[:\.]?\s*.+?)$", re.MULTILINE
        )

        parts = section_pattern.split(text)

        sections = []
        if len(parts) <= 1:
            # No section headers found; treat entire text as one section
            sections.append(("General", text))
        else:
            # parts[0] is text before the first header (preamble)
            if parts[0].strip():
                sections.append(("Introduction", parts[0].strip()))

            # Iterate pairs: header, body
            for i in range(1, len(parts), 2):
                title = parts[i].strip()
                body = parts[i + 1].strip() if i + 1 < len(parts) else ""
                # Clean the title
                title = re.sub(r"^SECTION\s+\d+[:\.]?\s*", "", title).strip()
                if body:
                    sections.append((title, body))

        return sections

    def _split_into_paragraphs(self, text):
        """Split text into paragraphs (double newline or numbered items)."""
        # Split on double newlines
        raw_paragraphs = re.split(r"\n\s*\n", text)
        paragraphs = []

        for para in raw_paragraphs:
            stripped = para.strip()
            if stripped:
                paragraphs.append(stripped)

        return paragraphs

    def _chunk_paragraph(self, paragraph):
        """Sub-chunk a paragraph if it exceeds chunk_size."""
        if len(paragraph) <= self.chunk_size:
            return [paragraph]

        chunks = []
        lines = paragraph.split("\n")
        current = ""

        for line in lines:
            if len(current) + len(line) + 1 > self.chunk_size and current:
                chunks.append(current)
                # Overlap: keep trailing context
                overlap_text = current[-self.chunk_overlap:] if len(current) > self.chunk_overlap else current
                current = overlap_text + "\n" + line
            else:
                current = current + "\n" + line if current else line

        if current.strip():
            chunks.append(current)

        return chunks

    # ------------------------------------------------------------------
    # Retrieval
    # ------------------------------------------------------------------

    def retrieve(self, query, top_k=None, score_threshold=None):
        """
        Retrieve relevant chunks for a query using multi-query expansion.
        Splits a complex query (e.g., "Feature A, Feature B") into multiple sub-queries.

        Returns:
            str: Concatenated relevant context, or empty string.
        """
        if not self.enabled or not self.collection:
            return ""

        k = top_k or self.top_k
        threshold = score_threshold or self.score_threshold

        try:
            # 1. Multi-Query Expansion
            # Clean the query and split by commas, Chinese commas, and semicolons
            clean_query = query.replace("，", ",").replace(";", ",")
            sub_queries = [sq.strip() for sq in clean_query.split(",") if sq.strip()]
            
            # Add the full query itself as a broader context search
            queries_to_run = [query]
            if len(sub_queries) > 1:
                queries_to_run.extend(sub_queries)
            
            logger.info(f"Running multi-query RAG for {len(queries_to_run)} variations: {queries_to_run}")

            # 2. Execute Queries & Deduplicate
            all_filtered = []
            seen_chunks = set() # To store (source, chunk_index) tuples

            results = self.collection.query(
                query_texts=queries_to_run,
                n_results=k,
                include=["documents", "metadatas", "distances"]
            )

            # results["documents"] is a list of lists, one for each query text
            for q_idx in range(len(queries_to_run)):
                if not results["documents"][q_idx]:
                    continue

                for doc, meta, dist in zip(
                    results["documents"][q_idx],
                    results["metadatas"][q_idx],
                    results["distances"][q_idx]
                ):
                    if dist <= threshold:
                        chunk_id = (meta.get("source"), meta.get("chunk_index"))
                        
                        # Only add if we haven't seen this exact chunk yet
                        if chunk_id not in seen_chunks:
                            seen_chunks.add(chunk_id)
                            all_filtered.append({
                                "text": doc,
                                "section": meta.get("section", "Unknown"),
                                "source": meta.get("source", "Unknown"),
                                "score": round(1 - dist, 3),  # Convert to similarity
                            })

            if not all_filtered:
                logger.info(f"All results filtered out (threshold={threshold})")
                return ""

            # Ensure we don't return an absurd amount of text that breaks max context length
            # Sort by score descending and take the top N (e.g., top_k * 2)
            all_filtered.sort(key=lambda x: x["score"], reverse=True)
            max_chunks = k * 2
            final_chunks = all_filtered[:max_chunks]

            # 3. Format context with section headers
            context_parts = []
            
            # --- NEW: GraphRAG Deterministic Context Injection ---
            graph_context = self.retrieve_from_graph(query)
            if graph_context:
                context_parts.append(
                    f"[Source: TCM Knowledge Graph (GraphRAG) | Section: Absolute Clinical Rules | "
                    f"Relevance: 1.0]\n{graph_context}"
                )
            # -----------------------------------------------------

            for item in final_chunks:
                context_parts.append(
                    f"[Source: {item['source']} | Section: {item['section']} | "
                    f"Relevance: {item['score']}]\n{item['text']}"
                )

            context = "\n\n---\n\n".join(context_parts)
            logger.info(f"Multi-query retrieved {len(final_chunks)} unique chunks + GraphRAG context.")
            return context

        except Exception as e:
            logger.error(f"Retrieval failed: {e}", exc_info=True)
            return ""

    def retrieve_from_graph(self, query):
        """
        Traverses the NetworkX TCM Knowledge Graph to find exact matches for the query.
        This provides 100% deterministic, hallucination-free facts.
        Traverses INDICATES, TREATED_BY, DIET_THERAPY, WESTERN_CORRELATE, and ACUPRESSURE edges.
        """
        if not self.graph:
            return ""

        extracted_facts = []
        lower_query = query.lower()

        # Iterate through nodes to find direct mentions in the query
        for node, attr in self.graph.nodes(data=True):
            node_label = attr.get('label', '').lower()
            if node_label and node_label in lower_query:
                # We found a detected clinical feature! Traverse its edges
                neighbors = self.graph.successors(node)
                for neighbor in neighbors:
                    edge_data = self.graph.get_edge_data(node, neighbor)
                    relation = edge_data.get('relation', 'RELATED_TO')
                    neighbor_label = self.graph.nodes[neighbor].get('label', neighbor)
                    
                    fact = f"GRAPH_RULE: {attr.get('label')} -[{relation}]-> {neighbor_label}"
                    extracted_facts.append(fact)
                    
                    # Multi-hop traversal from Pattern nodes
                    if relation == "INDICATES":
                        pattern_neighbors = self.graph.successors(neighbor)
                        for p_neighbor in pattern_neighbors:
                            p_edge_data = self.graph.get_edge_data(neighbor, p_neighbor)
                            p_relation = p_edge_data.get('relation', '')
                            p_label = self.graph.nodes[p_neighbor].get('label', p_neighbor)
                            
                            # Traverse all treatment-related edge types
                            if p_relation in ("TREATED_BY", "DIET_THERAPY", "WESTERN_CORRELATE", "ACUPRESSURE"):
                                p_fact = f"GRAPH_RULE: {neighbor_label} -[{p_relation}]-> {p_label}"
                                if p_fact not in extracted_facts:
                                    extracted_facts.append(p_fact)

        if extracted_facts:
            return "CLINICAL LOGIC CHAIN:\n" + "\n".join(set(extracted_facts))
        return ""

    def retrieve_with_scores(self, query, top_k=None):
        """Retrieve chunks with full metadata and scores (for the API). Uses multi-query expansion."""
        if not self.enabled or not self.collection:
            return []

        k = top_k or self.top_k

        try:
            clean_query = query.replace("，", ",").replace(";", ",")
            sub_queries = [sq.strip() for sq in clean_query.split(",") if sq.strip()]
            
            queries_to_run = [query]
            if len(sub_queries) > 1:
                queries_to_run.extend(sub_queries)

            results = self.collection.query(
                query_texts=queries_to_run,
                n_results=k,
                include=["documents", "metadatas", "distances"]
            )

            items = []
            seen_chunks = set()

            for q_idx in range(len(queries_to_run)):
                if not results["documents"][q_idx]:
                    continue

                for doc, meta, dist in zip(
                    results["documents"][q_idx],
                    results["metadatas"][q_idx],
                    results["distances"][q_idx]
                ):
                    chunk_id = (meta.get("source"), meta.get("chunk_index"))
                    
                    if chunk_id not in seen_chunks:
                        seen_chunks.add(chunk_id)
                        items.append({
                            "text": doc[:200] + "..." if len(doc) > 200 else doc,
                            "section": meta.get("section", "Unknown"),
                            "source": meta.get("source", "Unknown"),
                            "distance": round(dist, 4),
                            "similarity": round(1 - dist, 4),
                        })

            # Sort by similarity
            items.sort(key=lambda x: x["similarity"], reverse=True)
            return items[:(k*2)]

        except Exception as e:
            logger.error(f"Scored retrieval failed: {e}", exc_info=True)
            return []

    # ------------------------------------------------------------------
    # Management
    # ------------------------------------------------------------------

    def rebuild(self):
        """Hot-reload: re-index all documents. Thread-safe."""
        with self._build_lock:
            logger.info("Rebuilding index...")
            self._build_index()
            return self.status()

    def toggle(self, enabled=None):
        """Enable or disable RAG at runtime."""
        if enabled is not None:
            self.enabled = enabled
        else:
            self.enabled = not self.enabled
        logger.info(f"RAG {'enabled' if self.enabled else 'disabled'}")
        return self.enabled

    def status(self):
        """Return engine health info."""
        return {
            "enabled": self.enabled,
            "chunk_count": self.collection.count() if self.collection else 0,
            "documents": self.document_sources,
            "last_rebuild": self.last_rebuild,
            "kb_directory": self.kb_dir,
            "db_directory": self.db_dir,
            "config": {
                "chunk_size": self.chunk_size,
                "chunk_overlap": self.chunk_overlap,
                "top_k": self.top_k,
                "score_threshold": self.score_threshold,
            }
        }
