from physimat_rag.ingestion.loaders import load_document
from physimat_rag.ingestion.chunking import chunk_records
from physimat_rag.rag.embeddings import LocalEmbeddingModel
from physimat_rag.rag.vector_store import ChromaKnowledgeStore
from physimat_rag.guardrails import validate_file, validate_question
from physimat_rag.llm import LLMClient

from physimat_rag.agents.supervisor import SupervisorAgent
from physimat_rag.agents.retrieval import RetrievalAgent
from physimat_rag.agents.reasoning import ReasoningAgent
from physimat_rag.agents.physics import PhysicsAgent
from physimat_rag.agents.falsification import FalsificationAgent
from physimat_rag.agents.validation import ValidationAgent
from physimat_rag.agents.response import ResponseAgent


class PhysiMatRAGPipeline:
    def __init__(self, settings):
        self.settings = settings
        self.embedding_model = LocalEmbeddingModel(settings.embedding_model)
        self.vector_store = ChromaKnowledgeStore(
            settings.persist_directory,
            settings.collection_name,
            self.embedding_model,
        )
        self.llm = LLMClient(settings.groq_api_key, settings.groq_model)

        self.supervisor = SupervisorAgent(self.llm)
        self.retrieval_agent = RetrievalAgent(self.vector_store, settings.top_k)
        self.reasoning_agent = ReasoningAgent(self.llm)
        self.physics_agent = PhysicsAgent(self.llm)
        self.falsification_agent = FalsificationAgent(self.llm)
        self.validation_agent = ValidationAgent(self.llm)
        self.response_agent = ResponseAgent(self.llm)

    def ingest_uploaded_files(self, uploaded_files):
        self.vector_store.clear()
        records = []
        file_summaries = []

        for uploaded in uploaded_files:
            data = uploaded.getvalue()
            validate_file(uploaded.name, data)
            loaded = load_document(uploaded.name, data)
            records.extend(loaded)
            file_summaries.append(
                {
                    "file": uploaded.name,
                    "records_extracted": len(loaded),
                }
            )

        chunks = chunk_records(
            records,
            self.settings.chunk_size,
            self.settings.chunk_overlap,
        )
        indexed = self.vector_store.add_records(chunks)

        return {
            "files_processed": len(file_summaries),
            "document_records": len(records),
            "chunks_indexed": indexed,
            "files": file_summaries,
        }

    def answer(self, question):
        safety = validate_question(question)
        q = safety["clean"]

        agent_trace = []

        if safety["prompt_injection_warning"]:
            return {
                "final_answer": (
                    "I cannot process this request because it attempts to override the "
                    "system's evidence or safety instructions. Rephrase it as a direct "
                    "question about the uploaded documents."
                ),
                "sources": [],
                "physics_check": {"status": "NOT_APPLICABLE"},
                "falsification": {"status": "NOT_APPLICABLE"},
                "validation": {
                    "decision": "REJECT",
                    "reason": "Prompt-injection pattern detected.",
                },
                "agent_trace": [{"agent": "SafetyGuardrail", "output": safety}],
                "safety": safety,
            }

        plan = self.supervisor.run(q)
        agent_trace.append({"agent": "SupervisorAgent", "output": plan})

        sources = self.retrieval_agent.run(q)
        agent_trace.append(
            {
                "agent": "RetrievalAgent",
                "output": {
                    "sources_retrieved": len(sources),
                    "top_sources": [
                        s.get("metadata", {}).get("source", "unknown") for s in sources
                    ],
                },
            }
        )

        if not sources:
            return {
                "final_answer": (
                    "The uploaded knowledge base does not contain retrievable evidence for this "
                    "question. Please upload relevant documents and try again."
                ),
                "sources": [],
                "physics_check": {"status": "NOT_APPLICABLE"},
                "falsification": {"status": "INSUFFICIENT_EVIDENCE"},
                "validation": {"decision": "INSUFFICIENT_EVIDENCE"},
                "agent_trace": agent_trace,
                "safety": safety,
            }

        draft = self.reasoning_agent.run(q, sources)
        agent_trace.append({"agent": "ReasoningAgent", "output": draft})

        physics = self.physics_agent.run(q, draft, sources)
        agent_trace.append({"agent": "PhysicsAgent", "output": physics})

        falsification = self.falsification_agent.run(q, draft, sources)
        agent_trace.append({"agent": "FalsificationAgent", "output": falsification})

        validation = self.validation_agent.run(
            q,
            draft,
            sources,
            physics,
            falsification,
        )
        agent_trace.append({"agent": "ValidationAgent", "output": validation})

        final_answer = self.response_agent.run(
            q,
            draft,
            sources,
            physics,
            falsification,
            validation,
        )
        agent_trace.append({"agent": "ResponseAgent", "output": final_answer})

        return {
            "final_answer": final_answer,
            "sources": sources,
            "physics_check": physics,
            "falsification": falsification,
            "validation": validation,
            "agent_trace": agent_trace,
            "safety": safety,
        }
