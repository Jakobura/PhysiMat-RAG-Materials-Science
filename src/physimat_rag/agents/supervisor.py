class SupervisorAgent:
    name = "SupervisorAgent"

    def __init__(self, llm):
        self.llm = llm

    def run(self, question):
        return self.llm.json(
            """You are the Supervisor Agent for PhysiMat-RAG.
Plan how a materials-science question should be handled.
Return JSON with keys:
intent, needs_retrieval, needs_physics_check, needs_falsification, needs_validation, plan.
The system is evidence-grounded and must not fabricate missing scientific facts.""",
            question,
        )
