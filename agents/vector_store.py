import os
import uuid
import datetime as dt
from typing import List, Dict, Any, Optional

try:
    import chromadb  # type: ignore
    from chromadb.utils import embedding_functions  # type: ignore
except Exception:
    chromadb = None  # type: ignore
    embedding_functions = None  # type: ignore


class VectorStore:
    """Thin wrapper around ChromaDB persistent collection for Apex Wealth."""

    def __init__(self, persist_dir: str = ".chroma", collection_name: str = "apex_wealth"):
        if chromadb is None or embedding_functions is None:
            raise ImportError(
                "chromadb is not installed. Please install dependencies: `pip install chromadb sentence-transformers` or `pip install -r requirements.txt`"
            )
        os.makedirs(persist_dir, exist_ok=True)
        self.client = chromadb.PersistentClient(path=persist_dir)
        # Default small, fast model; can be overridden via env
        model_name = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=model_name)
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_fn,
            metadata={"hnsw:space": "cosine"},
        )

    def new_run_id(self) -> str:
        return str(uuid.uuid4())

    def add_document(
        self,
        text: str,
        metadata: Dict[str, Any],
        run_id: Optional[str] = None,
        doc_id: Optional[str] = None,
    ) -> str:
        rid = run_id or self.new_run_id()
        did = doc_id or str(uuid.uuid4())
        meta = dict(metadata)
        meta.setdefault("run_id", rid)
        meta.setdefault("timestamp", dt.datetime.utcnow().isoformat())
        self.collection.add(documents=[text], metadatas=[meta], ids=[did])
        return did

    def query_similar(
        self,
        text: str,
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        return self.collection.query(query_texts=[text], n_results=n_results, where=where)

    def get_by_run_id(self, run_id: str) -> List[Dict[str, Any]]:
        # Chroma doesn't filter by run_id directly without a query; use where and a dummy query
        res = self.collection.query(query_texts=["run"], n_results=50, where={"run_id": run_id})
        docs = []
        for i in range(len(res.get("ids", [[]])[0])):
            docs.append({
                "id": res["ids"][0][i],
                "document": res["documents"][0][i],
                "metadata": res["metadatas"][0][i],
            })
        return docs


