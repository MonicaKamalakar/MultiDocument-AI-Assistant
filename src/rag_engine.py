import os

from src.loader import load_pdf
from src.vector_store import create_vector_store
from src.llm import llm


class RAGEngine:

    def __init__(self):

        self.vector_stores = {}
        self.documents = {}

    def upload_pdf(self, pdf_path):

        pdf_name = os.path.splitext(
            os.path.basename(pdf_path)
        )[0]

        chunks = load_pdf(pdf_path)

        self.documents[pdf_name] = chunks

        self.vector_stores[pdf_name] = create_vector_store(
            chunks,
            pdf_name
        )

        return pdf_name

    def list_documents(self):

        return list(self.documents.keys())

    def retrieve(self, question):

        question = question.lower()

        summary_words = [
            "summary",
            "summarize",
            "overview",
            "whole document",
            "entire document"
        ]

        docs = []

        for pdf_name in self.vector_stores:

            if any(word in question for word in summary_words):

                docs.extend(
                    self.documents[pdf_name]
                )

            else:

                retriever = self.vector_stores[pdf_name].as_retriever(
                    search_type="mmr",
                    search_kwargs={
                        "k": 6,
                        "fetch_k": 20
                    }
                )

                docs.extend(
                    retriever.invoke(question)
                )

        return docs

    def ask(self, question):

        docs = self.retrieve(question)

        context = "\n\n".join(
            doc.page_content
            for doc in docs
        )

        prompt = f"""
You are Monica AI Studio.

Use ONLY the supplied context.

If the answer is not found say:

I couldn't find that information in the uploaded documents.

Context:

{context}

Question:

{question}
"""

        return llm.stream(prompt), docs