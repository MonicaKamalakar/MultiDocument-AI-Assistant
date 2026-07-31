from src.memory import ConversationMemory
from src.rag_engine import RAGEngine


class MonicaAssistant:

    def __init__(self):

        self.memory = ConversationMemory()
        self.rag = RAGEngine()

    def upload_pdf(self, pdf_path):

        return self.rag.upload_pdf(pdf_path)

    def list_documents(self):

        return self.rag.list_documents()

    def clear_memory(self):

        self.memory.clear()

    def chat(self, question):

        self.memory.add(
            "user",
            question
        )

        response_stream, docs = self.rag.ask(question)

        return response_stream, docs

    def remember_response(self, response):

        self.memory.add(
            "assistant",
            response
        )