import tempfile
import streamlit as st

from src.assistant import MonicaAssistant

st.set_page_config(
    page_title="🤖 Monica AI Studio",
    page_icon="🤖",
    layout="wide"
)

# ---------------- Session State ----------------

if "assistant" not in st.session_state:
    st.session_state.assistant = MonicaAssistant()

if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------- Header ----------------

st.title("🤖 Monica AI Studio")

# ---------------- Sidebar ----------------

with st.sidebar:

    st.header("📂 Documents")

    uploaded_files = st.file_uploader(
        "Upload PDFs",
        type=["pdf"],
        accept_multiple_files=True
    )

    if uploaded_files:

        uploaded_names = st.session_state.assistant.list_documents()

        for uploaded_file in uploaded_files:

            pdf_name = uploaded_file.name.rsplit(".", 1)[0]

            if pdf_name not in uploaded_names:

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=".pdf"
                ) as tmp:

                    tmp.write(uploaded_file.getvalue())

                    pdf_path = tmp.name

                with st.spinner(f"Indexing {uploaded_file.name}..."):

                    st.session_state.assistant.upload_pdf(pdf_path)

        st.success("Documents indexed successfully!")

    st.divider()

    st.subheader("Loaded Documents")

    docs = st.session_state.assistant.list_documents()

    if docs:

        for doc in docs:
            st.write(f"📄 {doc}")

    else:
        st.caption("No documents uploaded.")

    st.divider()

    if st.button("🗑 Clear Chat"):

        st.session_state.messages = []
        st.session_state.assistant.clear_memory()

        st.rerun()

# ---------------- Chat History ----------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

# ---------------- Chat ----------------

if st.session_state.assistant.list_documents():

    if prompt := st.chat_input("Ask anything about your documents..."):

        st.session_state.messages.append(
            {
                "role": "user",
                "content": prompt
            }
        )

        with st.chat_message("user"):

            st.markdown(prompt)

        with st.chat_message("assistant"):

            placeholder = st.empty()

            response_stream, docs = st.session_state.assistant.chat(prompt)

            full_response = ""

            for chunk in response_stream:

                if chunk.content:

                    full_response += chunk.content

                    placeholder.markdown(full_response + "▌")

            placeholder.markdown(full_response)

            st.session_state.assistant.remember_response(full_response)

            with st.expander("📄 Sources"):

                shown = set()

                for doc in docs:

                    name = doc.metadata.get("source", "").split("/")[-1]

                    page = doc.metadata.get(
                        "page_label",
                        doc.metadata.get("page", "?")
                    )

                    key = (name, page)

                    if key not in shown:

                        shown.add(key)

                        st.write(f"**{name}** — Page {page}")

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": full_response
            }
        )