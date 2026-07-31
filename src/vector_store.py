import os
from langchain_chroma import Chroma
from src.embeddings import embedding_model


DB_PATH = "data/chroma"


def create_vector_store(chunks, pdf_name):

    persist_directory = os.path.join(DB_PATH, pdf_name)

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        persist_directory=persist_directory
    )

    return vector_store


def load_vector_store(pdf_name):

    persist_directory = os.path.join(DB_PATH, pdf_name)

    return Chroma(
        persist_directory=persist_directory,
        embedding_function=embedding_model
    )