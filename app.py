"""Interactive Streamlit interface for the PhysiMat-RAG capstone project."""
import json
import sys
from html import escape
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import streamlit as st
from physimat_rag.config import Settings
from physimat_rag.pipeline import PhysiMatRAGPipeline

st.set_page_config(page_title="PhysiMat-RAG | Evidence Copilot", page_icon="⚛️",
                   layout="wide", initial_sidebar_state="expanded")
st.markdown("""
<style>
:root{
  --navy:#0B1F3A;--blue:#2563EB;--cyan:#0891B2;--teal:#0F766E;
  --violet:#7C3AED;--coral:#F97316;--gold:#FBBF24;--green:#16A34A;
  --ink:#17324D;--muted:#64748B;--line:#D8E4F0;--panel:#FFFFFF;
}
.stApp{background:linear-gradient(135deg,#F7FAFF 0%,#EEF9F7 46%,#FFF8ED 100%);color:var(--ink)}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0B1F3A 0%,#123A5A 48%,#0F766E 100%)}
[data-testid="stSidebar"] *{color:#F8FAFC}
[data-testid="stSidebar"] .stButton button{background:linear-gradient(90deg,#FBBF24,#F97316);color:#0B1F3A;border:0;font-weight:800}
.hero{padding:1.8rem 1.9rem;border-radius:24px;background:linear-gradient(118deg,#0B1F3A 0%,#2563EB 36%,#7C3AED 67%,#0F766E 100%);color:white;box-shadow:0 18px 45px rgba(11,31,58,.20);margin-bottom:1rem;position:relative;overflow:hidden}
.hero:after{content:"";position:absolute;width:220px;height:220px;border-radius:50%;right:-70px;top:-80px;background:rgba(251,191,36,.22)}
.hero h1{color:white;margin:0;font-size:2.35rem;letter-spacing:-.035em}.hero p{color:#E7F0FF;margin:.5rem 0 0;max-width:930px;font-size:1.02rem}.eyebrow{color:#FDE68A;font-size:.78rem;font-weight:900;letter-spacing:.13em}
.status-card{padding:1rem 1.1rem;border:1px solid var(--line);border-radius:17px;background:rgba(255,255,255,.94);min-height:112px;box-shadow:0 7px 20px rgba(37,99,235,.06)}
.status-card .label{color:#64748B;font-size:.74rem;font-weight:800;text-transform:uppercase;letter-spacing:.05em}.status-card .value{color:var(--navy);font-size:1.72rem;font-weight:900;margin:.15rem 0}.status-card .hint{color:#486581;font-size:.79rem}
.agent-strip{padding:.78rem 1rem;border-left:5px solid var(--teal);border-radius:11px;background:linear-gradient(90deg,#E7FAF4,#F5FFFC);color:#134E4A;margin:.38rem 0;box-shadow:0 3px 10px rgba(15,118,110,.06)}
.source-card{padding:.95rem 1rem;border:1px solid #BFD7FF;border-radius:13px;background:linear-gradient(90deg,#F8FBFF,#F4F2FF);margin:.58rem 0}.source-title{font-weight:900;color:#1E3A8A}.source-meta{color:#64748B;font-size:.78rem}
.ribbon{display:flex;gap:.55rem;flex-wrap:wrap;margin:.3rem 0 1rem}.pill{padding:.42rem .7rem;border-radius:999px;font-size:.78rem;font-weight:800;color:white}.p1{background:#2563EB}.p2{background:#7C3AED}.p3{background:#0F766E}.p4{background:#F97316}.p5{background:#0891B2}.p6{background:#16A34A}.p7{background:#B45309}
.callout{padding:1rem 1.1rem;border-radius:14px;background:linear-gradient(100deg,#FFF7ED,#FFFBEB);border:1px solid #FED7AA;color:#7C2D12;margin:.5rem 0 1rem}
.stButton button{border-radius:11px;font-weight:800;transition:.15s ease}.stButton button:hover{transform:translateY(-1px)}.stButton button[kind="primary"]{background:linear-gradient(90deg,#2563EB,#7C3AED,#0F766E);border:0}
div[data-testid="stChatMessage"]{border:1px solid var(--line);border-radius:15px;background:rgba(255,255,255,.96);box-shadow:0 4px 14px rgba(15,23,42,.04)}
[data-testid="stMetric"]{background:white;border:1px solid var(--line);padding:.7rem;border-radius:14px}
</style>""", unsafe_allow_html=True)

def card(label, value, hint):
    st.markdown(f'<div class="status-card"><div class="label">{label}</div>'
                f'<div class="value">{value}</div><div class="hint">{hint}</div></div>',
                unsafe_allow_html=True)

def location(meta):
    bits = [f"{k} {meta[k]}" for k in ("page", "sheet", "row") if meta.get(k)]
    return " · ".join(bits) or "document text"

def render_sources(sources, expand_first=True):
    if not sources:
        st.info("No evidence was retrieved for this question.")
    for index, item in enumerate(sources, 1):
        meta, distance = item.get("metadata", {}), item.get("distance")
        similarity = max(0.0, min(1.0, 1.0 - distance)) if isinstance(distance, (int, float)) else None
        score = f"{similarity:.0%} semantic similarity" if similarity is not None else "score unavailable"
        source_name = escape(str(meta.get("source", "Unknown source")))
        source_location = escape(location(meta))
        st.markdown(f'<div class="source-card"><div class="source-title">[{index}] '
                    f'{source_name}</div><div class="source-meta">'
                    f'{source_location} · {score}</div></div>', unsafe_allow_html=True)
        with st.expander("View retrieved passage", expanded=(index == 1 and expand_first)):
            st.write(item.get("text", ""))

def render_trace(trace):
    descriptions = {
        "SupervisorAgent":"Planned the evidence and validation workflow",
        "RetrievalAgent":"Located the most relevant indexed passages",
        "ReasoningAgent":"Drafted a source-grounded response",
        "PhysicsAgent":"Checked quantitative and physical consistency",
        "FalsificationAgent":"Searched for contradictions and evidence gaps",
        "ValidationAgent":"Applied the reliability decision gate",
        "ResponseAgent":"Produced the final cited answer",
        "SafetyGuardrail":"Blocked unsafe instruction-overriding language",
    }
    for step, event in enumerate(trace, 1):
        name = event.get("agent", "Agent")
        st.markdown(f'<div class="agent-strip"><b>{step}. {name}</b><br>'
                    f'<small>{descriptions.get(name,"Completed")}</small></div>',
                    unsafe_allow_html=True)
        with st.expander(f"Inspect {name} output"):
            st.json(event.get("output", {}))

def export_result(question, result):
    return json.dumps({"generated_at_utc":datetime.now(timezone.utc).isoformat(),
                       "question":question, **result}, indent=2, default=str)

@st.cache_resource(show_spinner=False)
def build_pipeline():
    return PhysiMatRAGPipeline(settings=Settings())

settings = Settings()
try:
    pipeline, startup_error = build_pipeline(), None
except Exception as exc:
    pipeline, startup_error = None, str(exc)

for key, default in {"history":[], "ingestion_summary":None, "question_seed":"", "last_action":"Ready"}.items():
    if key not in st.session_state:
        st.session_state[key] = default

st.markdown("""<section class="hero"><div class="eyebrow">EVIDENCE-FIRST MATERIALS INTELLIGENCE</div>
<h1>⚛️ PhysiMat-RAG</h1><p>Upload scientific files, retrieve traceable evidence, and run a
physics-grounded, falsification-gated multi-agent analysis—without losing sight of the source.</p>
</section>""", unsafe_allow_html=True)
st.markdown("""<div class="ribbon"><span class="pill p1">Semantic RAG</span><span class="pill p2">7-Agent Reasoning</span><span class="pill p3">Physics Checks</span><span class="pill p4">Falsification Gate</span><span class="pill p5">Traceable Evidence</span><span class="pill p6">Local Embeddings</span><span class="pill p7">Groq LLM</span></div>""", unsafe_allow_html=True)

stats = pipeline.vector_store.stats() if pipeline else {"chunks":0, "sources":[]}
summary = st.session_state.ingestion_summary or {}
for col, args in zip(st.columns(4), [
    ("Knowledge base", "Ready" if stats["chunks"] else "Empty", "Persistent Chroma collection"),
    ("Indexed chunks", stats["chunks"], "Semantic evidence units"),
    ("Documents", len(stats["sources"]), "Unique indexed sources"),
    ("LLM connection", "Configured" if settings.groq_api_key else "Key needed", settings.groq_model),
]):
    with col: card(*args)

with st.sidebar:
    st.markdown("## ⚙️ Analysis controls")
    top_k = st.slider("Evidence passages", 2, 12, int(settings.top_k),
                      help="Number of chunks supplied to the agents.")
    show_technical = st.toggle("Show technical details", value=False)
    evidence_expanded = st.toggle("Expand first evidence passage", value=True)
    answer_density = st.radio("Answer view", ["Focused", "Detailed"], horizontal=True,
                              help="Controls how much supporting analysis is opened in the interface.")
    if st.button("Reset conversation", use_container_width=True, disabled=not st.session_state.history):
        st.session_state.history = []
        st.session_state.last_action = "Conversation reset"
        st.rerun()
    st.caption(f"Embedding: {settings.embedding_model.split('/')[-1]}")
    st.caption(f"LLM: {settings.groq_model}")
    st.divider()
    st.markdown("## 📚 Knowledge base")
    uploaded_files = st.file_uploader("Add PDF, TXT, CSV, or Excel files",
        type=["pdf","txt","csv","xlsx","xls"], accept_multiple_files=True,
        help="Maximum 25 MB per file. Processing replaces the current index.")
    process_clicked = st.button("Build knowledge base", type="primary",
        use_container_width=True, disabled=not uploaded_files or pipeline is None)
    clear_clicked = st.button("Clear knowledge base", use_container_width=True,
        disabled=not stats["chunks"] or pipeline is None)
    st.divider()
    st.caption("Answers are decision support, not a substitute for expert or experimental review.")

if startup_error:
    st.error(f"The application could not initialize: {startup_error}")
    st.stop()
if clear_clicked:
    pipeline.vector_store.clear()
    st.session_state.ingestion_summary, st.session_state.history = None, []
    st.success("The local knowledge base was cleared.")
    st.rerun()
if process_clicked:
    try:
        with st.status("Building the evidence index…", expanded=True) as status:
            st.write("Validating, extracting, chunking, embedding, and indexing")
            summary = pipeline.ingest_uploaded_files(uploaded_files)
            status.update(label="Knowledge base ready", state="complete", expanded=False)
        st.session_state.ingestion_summary, st.session_state.history = summary, []
        st.toast(f"Indexed {summary['chunks_indexed']} chunks from {summary['files_processed']} files", icon="✅")
        st.rerun()
    except Exception as exc:
        st.error(f"Document processing failed: {exc}")

readiness = "Ready for analysis" if stats["chunks"] and settings.groq_api_key else ("Add a Groq key" if stats["chunks"] else "Build the knowledge base")
st.markdown(f'<div class="callout"><b>Current workflow status:</b> {readiness}. Use the colored controls in the sidebar, then inspect evidence, physics, falsification, validation, and agent trace for every completed analysis.</div>', unsafe_allow_html=True)

workspace, evidence_tab, process_tab, guide_tab, instructor_tab = st.tabs(
    ["💬 Analysis workspace","🔎 Evidence library","🧭 Agent workflow","📘 Project guide","🎓 Instructor test"])
with workspace:
    st.markdown("### Ask the indexed evidence")
    st.caption("Weak or absent evidence triggers a qualified response.")
    examples = ["Which sample had the smallest reported particle size?",
                "What evidence contradicts the main reported trend?",
                "Are the reported values physically consistent?"]
    selected_prompt = st.selectbox("Question starter", ["Choose a guided question…"] + examples, index=0)
    run_guided = st.button("Run guided question", use_container_width=True,
                           disabled=selected_prompt == "Choose a guided question…")
    example_question = selected_prompt if run_guided else None
    for col, example in zip(st.columns(3), examples):
        if col.button(example, use_container_width=True):
            example_question = example
    for entry in st.session_state.history:
        with st.chat_message("user"): st.write(entry["question"])
        with st.chat_message("assistant"): st.markdown(entry["result"]["final_answer"])
    typed_question = st.chat_input("Ask a question about the uploaded evidence…",
        disabled=not stats["chunks"] or not settings.groq_api_key)
    question = typed_question or example_question
    if not stats["chunks"]:
        st.info("Upload and process documents in the sidebar to begin.", icon="📥")
    elif not settings.groq_api_key:
        st.warning("Set GROQ_API_KEY in a local .env file, then restart the app.", icon="🔐")
    if question:
        pipeline.retrieval_agent.top_k = top_k
        with st.chat_message("user"): st.write(question)
        with st.chat_message("assistant"):
            try:
                with st.status("Running the multi-agent evidence workflow…", expanded=True) as status:
                    st.write("Planning, retrieving, reasoning, checking physics, and falsifying")
                    result = pipeline.answer(question)
                    status.update(label="Analysis complete", state="complete", expanded=False)
                st.markdown(result["final_answer"])
                st.session_state.history.append({"question":question, "result":result})
                decision = result.get("validation",{}).get("decision","REVIEW")
                st.caption(f"Validation: **{decision}** · Evidence: **{len(result.get('sources',[]))} passages**")
                st.download_button("Download complete analysis (JSON)",
                    data=export_result(question, result), file_name="physimat_analysis.json",
                    mime="application/json")
            except Exception as exc:
                st.error(f"Analysis failed: {exc}")
    if st.session_state.history:
        latest = st.session_state.history[-1]["result"]
        st.markdown("#### Latest analysis details")
        validation = latest.get("validation", {})
        c1,c2,c3 = st.columns(3)
        c1.metric("Evidence passages", len(latest.get("sources", [])))
        c2.metric("Validation", validation.get("decision", "REVIEW"))
        c3.metric("Workflow steps", len(latest.get("agent_trace", [])))
        if answer_density == "Detailed":
            tabs = st.tabs(["Evidence","Physics","Falsification","Validation","Agent trace"])
            with tabs[0]: render_sources(latest.get("sources",[]), evidence_expanded)
            with tabs[1]: st.json(latest.get("physics_check",{}))
            with tabs[2]: st.json(latest.get("falsification",{}))
            with tabs[3]: st.json(latest.get("validation",{}))
            with tabs[4]: render_trace(latest.get("agent_trace",[]))
        else:
            tabs = st.tabs(["Evidence","Validation","Agent trace"])
            with tabs[0]: render_sources(latest.get("sources",[]), evidence_expanded)
            with tabs[1]: st.json(latest.get("validation",{}))
            with tabs[2]: render_trace(latest.get("agent_trace",[]))

with evidence_tab:
    st.markdown("### Indexed source inventory")
    if stats["sources"]:
        st.dataframe([{"Source":x["source"],"Chunks":x["chunks"]} for x in stats["sources"]],
                     use_container_width=True, hide_index=True)
        if summary.get("files"):
            with st.expander("Latest ingestion details"): st.json(summary)
    else: st.info("No documents are indexed yet.")
with process_tab:
    st.markdown("### Seven-agent reliability workflow")
    workflow = [("Supervisor","Plans the task"),("Retriever","Selects semantic evidence"),
        ("Reasoner","Builds a source-constrained draft"),("Physics specialist","Tests consistency"),
        ("Falsifier","Searches for contradictions"),("Validator","Applies the evidence gate"),
        ("Response agent","Returns a cited answer")]
    for i,(name,desc) in enumerate(workflow,1):
        st.markdown(f'<div class="agent-strip"><b>{i}. {name}</b> — {desc}</div>',
                    unsafe_allow_html=True)
    if show_technical:
        st.code("Upload → Parse → Chunk → Embed → Chroma → Retrieve → Agents → Cited answer")
with guide_tab:
    st.markdown("### Capstone implementation guide")
    st.markdown("""- **Formats:** PDF, TXT, CSV, XLSX, and XLS with metadata.
- **Semantic layer:** overlapping text chunks and intact tabular rows.
- **Knowledge store:** persistent Chroma collection with cosine retrieval.
- **Reliability:** file checks, prompt-injection refusal, physics tools, falsification,
  validation, and insufficient-evidence behavior.
- **Deployment:** local launch scripts and Docker configuration are included.""")
    st.info("Use a newly issued Groq key locally. Never add .env or credential files to the ZIP.")

with instructor_tab:
    st.markdown("### Instructor access and workability test")
    st.success("The full formal report is included at `docs/INSTRUCTOR_PROJECT_REPORT.docx`.")
    st.markdown("""
**Fast evaluation path**
1. Create and activate a Python virtual environment, then run `pip install -r requirements.txt`.
2. Copy `.env.example` to `.env`, add a newly issued `GROQ_API_KEY`, and run `streamlit run app.py`.
3. Open `http://localhost:8501` if the browser does not open automatically.
4. Upload the three files in `sample_data/`, select **Build knowledge base**, and confirm that document/chunk counters update.
5. Ask **Which sample had the smallest reported particle size?** and inspect Evidence, Physics, Falsification, Validation, and Agent trace.
6. Download the JSON analysis, change the retrieval slider, ask a second question, and then clear the knowledge base.
7. In a terminal run `python smoke_test.py`, `python -m pytest -q`, and `python -m compileall -q app.py src tests`.
""")
    st.markdown("#### Visual acceptance checklist")
    checklist = {
        "Seven-color capability ribbon is visible": True,
        "Sidebar controls respond": True,
        "Four system status cards are visible": True,
        "Five main tabs are navigable": True,
        "Knowledge-base build/clear controls are available": True,
    }
    st.dataframe([{"Check":k,"Expected": "PASS" if v else "REVIEW"} for k,v in checklist.items()],
                 hide_index=True, use_container_width=True)
    st.caption("End-to-end answer generation requires internet access and a valid Groq API key; embeddings are generated locally.")
st.divider()
st.caption("PhysiMat-RAG · Capstone prototype · Every conclusion requires qualified human review")
