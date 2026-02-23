# --- 1. THE CRITICAL FIXES (Must be first) ---
__import__('pysqlite3')
import sys
sys.modules['sqlite3'] = sys.modules.pop('pysqlite3')

try:
    import pydantic_settings
except ImportError:
    pass

# --- 2. IMPORTS (Updated for 2026) ---
import streamlit as st
import os
import json
import chromadb
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

st.set_page_config(page_title="Java Codebase Expert", page_icon="☕")
st.title("☕ Java Codebase Expert")

# --- 3. DATABASE CONNECTION ---
client = chromadb.HttpClient(host=os.getenv("CHROMA_HOST", "chromadb"), port=8000)
embeddings = OpenAIEmbeddings()
vector_store = Chroma(client=client, collection_name="java_docs", embedding_function=embeddings)

# --- 4. UI LOGIC ---
if st.sidebar.button("Re-Index Codebase"):
    with st.spinner("Indexing..."):
        documents = []
        if os.path.exists("codebase_knowledge.jsonl"):
            with open("codebase_knowledge.jsonl", "r") as f:
                for line in f:
                    data = json.loads(line)
                    documents.append(Document(page_content=data["text"], metadata=data["metadata"]))
            vector_store.add_documents(documents)
            st.sidebar.success("Done!")
        else:
            st.sidebar.error("JSONL file not found!")

# --- Modern Chat Logic (LCEL) ---
if prompt := st.chat_input("Ask about your code..."):
    st.chat_message("user").markdown(prompt)

    # 1. Setup the LLM
    llm = ChatOpenAI(model_name="gpt-4-turbo", temperature=0)

    # 2. Define the Prompt
    template = """Answer the question based only on the following code context:
    {context}

    Question: {question}
    """
    prompt_template = ChatPromptTemplate.from_template(template)

    # 3. Build the Chain (The LCEL Pipe Syntax)
    # This replaces RetrievalQA entirely
    retriever = vector_store.as_retriever()

    chain = (
        {"context": retriever, "question": RunnablePassthrough()}
        | prompt_template
        | llm
        | StrOutputParser()
    )

    with st.chat_message("assistant"):
        # Invoke the chain
        response = chain.invoke(prompt)
        st.markdown(response)