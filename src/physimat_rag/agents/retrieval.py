class RetrievalAgent:
    name = "RetrievalAgent"

    def __init__(self, vector_store, top_k=5):
        self.vector_store = vector_store
        self.top_k = top_k

    def run(self, question):
        return self.vector_store.search(question, top_k=self.top_k)
