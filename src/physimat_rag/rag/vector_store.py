import uuid
import chromadb


class ChromaKnowledgeStore:
    def __init__(self, persist_directory, collection_name, embedding_model):
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        self.embedding_model = embedding_model

    def clear(self):
        name = self.collection.name
        try:
            self.client.delete_collection(name)
        except Exception:
            pass
        self.collection = self.client.get_or_create_collection(
            name=name,
            metadata={"hnsw:space": "cosine"},
        )

    def stats(self):
        """Return collection counts for the UI without exposing document text."""
        count = self.collection.count()
        if count == 0:
            return {"chunks": 0, "sources": []}
        result = self.collection.get(include=["metadatas"])
        counts = {}
        for metadata in result.get("metadatas", []) or []:
            source = (metadata or {}).get("source", "Unknown source")
            counts[source] = counts.get(source, 0) + 1
        sources = [
            {"source": source, "chunks": chunks}
            for source, chunks in sorted(counts.items(), key=lambda item: item[0].lower())
        ]
        return {"chunks": count, "sources": sources}

    def add_records(self, records):
        if not records:
            return 0
        texts = [r.text for r in records]
        embeddings = self.embedding_model.encode_documents(texts)
        ids = [str(uuid.uuid4()) for _ in records]
        metadatas = [r.to_metadata() for r in records]

        self.collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
        )
        return len(records)

    def search(self, query, top_k=5):
        if self.collection.count() == 0:
            return []

        embedding = self.embedding_model.encode_query(query)
        n_results = min(top_k, self.collection.count())
        result = self.collection.query(
            query_embeddings=[embedding],
            n_results=n_results,
            include=["documents", "metadatas", "distances"],
        )

        output = []
        docs = result.get("documents", [[]])[0]
        metas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]

        for text, meta, distance in zip(docs, metas, distances):
            output.append(
                {
                    "text": text,
                    "metadata": meta or {},
                    "distance": float(distance),
                }
            )
        return output
