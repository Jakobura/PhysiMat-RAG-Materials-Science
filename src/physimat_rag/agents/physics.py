from physimat_rag.physics.tools import detect_and_calculate


class PhysicsAgent:
    name = "PhysicsAgent"

    def __init__(self, llm):
        self.llm = llm

    def run(self, question, draft_answer, sources):
        calculations = detect_and_calculate(question)
        evidence_text = "\n".join(src.get("text", "") for src in sources[:5])

        result = self.llm.json(
            """You are the Physics Consistency Agent for materials science and nanotechnology.
Evaluate whether the draft answer is consistent with basic physical principles and with the
retrieved evidence. Do not claim that a relationship was checked unless the available
information actually permits the check. Return JSON with:
status (PASS, CAUTION, FAIL, or NOT_APPLICABLE),
checks (array),
issues (array),
explanation.
Treat deterministic calculations supplied by the application as authoritative arithmetic,
but still assess whether they are relevant to the question.""",
            f"""QUESTION:
{question}

DRAFT ANSWER:
{draft_answer}

DETERMINISTIC PHYSICS TOOL RESULTS:
{calculations}

RETRIEVED EVIDENCE:
{evidence_text}
""",
        )
        result["deterministic_calculations"] = calculations
        return result
