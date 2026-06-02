import asyncio

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore

from qdrant_client import AsyncQdrantClient
from langchain_ollama import ChatOllama
from qdrant_client import QdrantClient

# from langchain_openai import ChatOpenAI


# ---------------------------
# CONFIG
# ---------------------------

QDRANT_URL = "http://localhost:6333"
COLLECTION_NAME = "my_documents"

# llm = ChatOpenAI(
#     model="gpt-4o-mini",
#     api_key="YOUR_API_KEY"
# )

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

qdrant_client = QdrantClient(
    url=QDRANT_URL
)


# ---------------------------
# INGEST DOCUMENT
# ---------------------------

async def ingest_document(file_path: str):

    loader = TextLoader(file_path)
    documents = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_documents(documents)

    vector_store = QdrantVectorStore.from_documents(
        documents=chunks,
        embedding=embedding_model,
        url=QDRANT_URL,
        collection_name=COLLECTION_NAME
    )

    print("Document indexed successfully")

    return vector_store


# ---------------------------
# LOAD EXISTING COLLECTION
# ---------------------------

def get_vector_store():

    return QdrantVectorStore(
        client=qdrant_client,
        collection_name=COLLECTION_NAME,
        embedding=embedding_model
    )


# ---------------------------
# RETRIEVE
# ---------------------------

async def retrieve(query: str):

    vector_store = get_vector_store()

    retriever = vector_store.as_retriever(
        search_kwargs={"k": 3}
    )

    import asyncio

    docs = await asyncio.to_thread(
        retriever.invoke,
        query
    )
    print(f"Retrieved {len(docs)} documents")

    return docs


# ---------------------------
# RAG CHAT
# ---------------------------

# async def ask_rag(question: str):

#     docs = await retrieve(question)

#     context = "\n\n".join(
#         doc.page_content
#         for doc in docs
#     )

#     prompt = f"""
# You are a helpful assistant.

# Context:
# {context}

# Question:
# {question}

# Answer:
# """

#     response = await llm.ainvoke(prompt)

#     return response.content


# # ---------------------------
# # MAIN
# # ---------------------------

async def main():

    _=await ingest_document(r"E:\1Altimade_chatbot\Zexampletext\tell about yourself.txt")

    answer = await retrieve(
        "What is this"
    )

    print("\nANSWER:")
    print(answer)



if __name__ == "__main__":
    asyncio.run(main())