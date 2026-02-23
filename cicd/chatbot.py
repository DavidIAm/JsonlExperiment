import json
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain.docstore.document import Document
from langchain.chains import RetrievalQA

# 1. LOAD: Read the JSONL file you generated in Java
documents = []
with open("codebase_knowledge.jsonl", "r") as f:
    for line in f:
        data = json.loads(line)
        # We put the 'text' (source code) as page_content
        # and keep the 'metadata' for filtering/searching
        doc = Document(
            page_content=data["text"],
            metadata=data["metadata"]
        )
        documents.append(doc)

# 2. EMBED & STORE: Convert code to vectors and save to a local DB
# Note: Requires OPENAI_API_KEY environment variable
embeddings = OpenAIEmbeddings()
vector_store = Chroma.from_documents(
    documents,
    embeddings,
    persist_directory="./chroma_db"
)

# 3. CHAT: Create the Retrieval Chain
llm = ChatOpenAI(model_name="gpt-4-turbo", temperature=0)
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=vector_store.as_retriever(search_kwargs={"k": 5})
)

# 4. QUERY: Ask the expert about your Java dependencies
query = "Which methods in the OrderService library are marked as @Transactional?"
response = qa_chain.invoke(query)

print(f"AI Response:\n{response['result']}")