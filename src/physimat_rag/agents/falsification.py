from physimat_rag.agents.reasoning import format_context


class FalsificationAgent:
    name = "FalsificationAgent"

    def __init__(self, llm):
        self.llm = llm

    def run(self, question, draft_answer, sources):
        context = format_context(sources)
        return self.llm.json(
            """You are the Falsification Agent for PhysiMat-RAG.
Actively try to disprove or weaken the draft answer using ONLY the retrieved sources.
Look for conflicting measurements, exceptions, incompatible units, contradictory documents,
unsupported causal claims, and evidence gaps.
Return JSON with:
status (NOT_FALSIFIED, PARTIALLY_FALSIFIED, FALSIFIED, or INSUFFICIENT_EVIDENCE),
supporting_evidence (array),
contradictory_evidence (array),
unresolved_issues (array),
explanation.
Do not invent contradictions.""",
            f"""QUESTION:
{question}

DRAFT ANSWER:
{draft_answer}

RETRIEVED EVIDENCE:
{context}
""",
        )
