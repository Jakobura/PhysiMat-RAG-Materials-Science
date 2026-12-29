def format_context(sources):
    blocks = []
    for i, src in enumerate(sources, start=1):
        meta = src.get("metadata", {})
        location = []
        if meta.get("page"):
            location.append(f"page {meta['page']}")
        if meta.get("sheet"):
            location.append(f"sheet {meta['sheet']}")
        label = meta.get("source", "unknown")
        if location:
            label += " (" + ", ".join(location) + ")"
        blocks.append(f"[SOURCE {i}: {label}]\n{src.get('text', '')}")
    return "\n\n".join(blocks)


class ReasoningAgent:
    name = "ReasoningAgent"

    def __init__(self, llm):
        self.llm = llm

    def run(self, question, sources):
        context = format_context(sources)
        return self.llm.text(
            """You are the Evidence Reasoning Agent for a materials-science RAG system.
Use ONLY the supplied retrieved evidence.
Separate direct observations from interpretation.
Do not invent measurements, citations, equations, mechanisms, or experimental conditions.
If evidence is insufficient, say so explicitly.
When using evidence, refer to [SOURCE n].""",
            f"QUESTION:\n{question}\n\nRETRIEVED EVIDENCE:\n{context}",
        )
