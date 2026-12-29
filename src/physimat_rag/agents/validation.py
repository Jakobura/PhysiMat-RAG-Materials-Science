from physimat_rag.agents.reasoning import format_context


class ValidationAgent:
    name = "ValidationAgent"

    def __init__(self, llm):
        self.llm = llm

    def run(self, question, draft_answer, sources, physics_check, falsification):
        context = format_context(sources)
        return self.llm.json(
            """You are the final Validation Agent for an evidence-grounded scientific RAG system.
Check:
1) whether major claims are supported by retrieved evidence,
2) whether source references correspond to supplied sources,
3) whether numbers/units are internally consistent,
4) whether physics or falsification findings require caution or rejection.
Return JSON with:
decision (ACCEPT, ACCEPT_WITH_CAUTION, INSUFFICIENT_EVIDENCE, or REJECT),
supported_claims (array),
unsupported_claims (array),
required_corrections (array),
explanation.
Be conservative.""",
            f"""QUESTION:
{question}

DRAFT ANSWER:
{draft_answer}

SOURCES:
{context}

PHYSICS CHECK:
{physics_check}

FALSIFICATION RESULT:
{falsification}
""",
        )
