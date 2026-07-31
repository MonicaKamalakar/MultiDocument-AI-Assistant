import os

from src.loader import load_pdf
from src.vector_store import create_vector_store
from src.llm import llm

vector_store = None
all_chunks = []


def ingest_pdf(pdf_path):
    global vector_store
    global all_chunks

    pdf_name = os.path.splitext(os.path.basename(pdf_path))[0]

    all_chunks = load_pdf(pdf_path)

    vector_store = create_vector_store(all_chunks, pdf_name)


def retrieve(question):

    question_lower = question.lower()

    summary_keywords = [
        "summary",
        "summarize",
        "overview",
        "entire document",
        "whole document",
        "main points"
    ]

    if any(word in question_lower for word in summary_keywords):

        return all_chunks

    retriever = vector_store.as_retriever(
        search_type="mmr",
        search_kwargs={
            "k": 6,
            "fetch_k": 20
        }
    )

    return retriever.invoke(question)


def ask(question):

    docs = retrieve(question)

    context = "\n\n".join(doc.page_content for doc in docs)

    prompt = f"""
You are an expert document assistant.

Use ONLY the supplied context.

If the answer is missing, say:

"I couldn't find that information in the uploaded document."

If the user asks for a summary,
produce a structured summary.

Context:
{context}

Question:
{question}
"""

    return llm.stream(prompt), docs