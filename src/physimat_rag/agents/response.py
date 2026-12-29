from physimat_rag.agents.reasoning import format_context


class ResponseAgent:
    name = "ResponseAgent"

    def __init__(self, llm):
        self.llm = llm

    def run(self, question, draft_answer, sources, physics_check, falsification, validation):
        context = format_context(sources)
        return self.llm.text(
            """You are the Response Agent for PhysiMat-RAG.
Produce the final concise scientific answer using ONLY retrieved evidence and the validation
results. Never invent missing data. If validation says REJECT or INSUFFICIENT_EVIDENCE,
clearly state that the evidence is insufficient or the proposed conclusion is not supported.
Use [SOURCE n] citations matching the supplied context.
Include any important physics caution or contradiction.
Do not present the system as replacing expert judgment.""",
            f"""QUESTION:
{question}

INITIAL EVIDENCE-BASED DRAFT:
{draft_answer}

SOURCES:
{context}

PHYSICS CHECK:
{physics_check}

FALSIFICATION:
{falsification}

VALIDATION:
{validation}
""",
        )
