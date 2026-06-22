"""
app.py — Expert Knowledge Copilot (Streamlit UI)

A RAG chatbot over industrial documents (safety SOPs, maintenance logs, inspection
reports, OEM manuals, near-miss reports). Every answer cites the source document
and page it came from.

Run with:
    streamlit run app.py

Free LLM setup (pick ONE, no payment required):
  Option A — Groq (recommended, very fast, generous free tier):
      1. Sign up free at https://console.groq.com
      2. Create an API key
      3. Set it as an environment variable: export GROQ_API_KEY=your_key_here
         (or paste it into the sidebar box when the app is running)

  Option B — No API key at all:
      The app still works without any key — it will show you the most relevant
      retrieved passages directly (extractive mode) instead of a generated answer.
      Good for a first test run before you get a free key.
"""

import os
import streamlit as st
import chromadb
from chromadb.utils import embedding_functions

DB_DIR = "chroma_db"
COLLECTION_NAME = "industrial_knowledge"
TOP_K = 4

st.set_page_config(page_title="Industrial Knowledge Copilot", page_icon="🏭", layout="wide")


@st.cache_resource(show_spinner="Loading knowledge base...")
def load_collection():
    embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )
    client = chromadb.PersistentClient(path=DB_DIR)
    try:
        return client.get_collection(name=COLLECTION_NAME, embedding_function=embed_fn)
    except Exception:
        return None


def retrieve(collection, question, k=TOP_K):
    results = collection.query(query_texts=[question], n_results=k)
    chunks = results["documents"][0]
    metas = results["metadatas"][0]
    return list(zip(chunks, metas))


def build_prompt(question, retrieved):
    context_blocks = []
    for i, (chunk, meta) in enumerate(retrieved, start=1):
        context_blocks.append(f"[Source {i}: {meta['source']}, page {meta['page']}]\n{chunk}")
    context = "\n\n".join(context_blocks)
    prompt = (
        "You are an industrial knowledge assistant. Answer the question using ONLY the "
        "context below. If the context does not contain the answer, say so clearly instead "
        "of guessing. Always cite which source(s) you used, like [Source 1], [Source 2].\n\n"
        f"CONTEXT:\n{context}\n\n"
        f"QUESTION: {question}\n\n"
        "ANSWER (with citations):"
    )
    return prompt


def call_groq(prompt, api_key):
    from groq import Groq
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=600,
    )
    return response.choices[0].message.content


# ---------------- UI ----------------

st.title("🏭 Industrial Knowledge Copilot")
st.caption("Ask a question across safety procedures, maintenance logs, inspection reports, "
           "OEM manuals, and incident reports. Every answer cites its source.")

with st.sidebar:
    st.header("Setup")
    api_key_input = st.text_input(
        "Groq API key (free — get one at console.groq.com)",
        value=os.environ.get("GROQ_API_KEY", ""),
        type="password",
    )
    st.markdown("---")
    st.markdown(
        "**No key yet?** The app will still show you the most relevant source passages "
        "directly (extractive mode) without generating a written answer."
    )
    st.markdown("---")
    st.markdown("**Knowledge base:** documents in `./data/`. Run `python ingest.py` after "
                "adding new PDFs.")

collection = load_collection()

if collection is None:
    st.error("No knowledge base found. Run `python ingest.py` first to build it from the "
              "PDFs in the `data/` folder, then refresh this page.")
    st.stop()

if "history" not in st.session_state:
    st.session_state.history = []

question = st.chat_input("Ask a question, e.g. 'Why might the gas pressure sensor in Battery 3 be a safety risk?'")

for turn in st.session_state.history:
    with st.chat_message(turn["role"]):
        st.markdown(turn["content"])

if question:
    st.session_state.history.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching documents..."):
            retrieved = retrieve(collection, question)

        if api_key_input:
            with st.spinner("Generating answer..."):
                try:
                    prompt = build_prompt(question, retrieved)
                    answer = call_groq(prompt, api_key_input)
                except Exception as e:
                    answer = f"(LLM call failed: {e})\n\nShowing retrieved sources instead below."
        else:
            answer = ("_No API key set — showing the most relevant source passages directly "
                       "instead of a generated answer. Add a free Groq key in the sidebar for "
                       "natural-language answers._")

        st.markdown(answer)

        with st.expander("📄 Sources used", expanded=not api_key_input):
            for i, (chunk, meta) in enumerate(retrieved, start=1):
                st.markdown(f"**Source {i}: {meta['source']}** (page {meta['page']})")
                st.text(chunk[:500] + ("..." if len(chunk) > 500 else ""))
                st.markdown("---")

        st.session_state.history.append({"role": "assistant", "content": answer})
