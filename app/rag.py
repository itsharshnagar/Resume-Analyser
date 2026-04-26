# import os
# from langchain_community.document_loaders import PyPDFLoader
# from langchain_text_splitters import CharacterTextSplitter
# from langchain_openai import OpenAIEmbeddings
# from langchain_community.vectorstores import FAISS

# def process_pdf(file_path):
#     loader = PyPDFLoader(file_path)
#     documents = loader.load()

#     text_splitter = CharacterTextSplitter(
#         chunk_size=500,
#         chunk_overlap=50
#     )
#     docs = text_splitter.split_documents(documents)

#     embeddings = OpenAIEmbeddings()
#     vectorstore = FAISS.from_documents(docs, embeddings)

#     return vectorstore


# def query_pdf(vectorstore, query):
#     docs = vectorstore.similarity_search(query)

#     context = "\n".join([doc.page_content for doc in docs])

#     return context


import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

def process_pdf(file_path):
    loader = PyPDFLoader(file_path)
    documents = loader.load()

    text_splitter = CharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    docs = text_splitter.split_documents(documents)

    # Free local embeddings - no API key needed
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )
    vectorstore = FAISS.from_documents(docs, embeddings)

    return vectorstore

def query_pdf(vectorstore, query):
    docs = vectorstore.similarity_search(query)
    context = "\n".join([doc.page_content for doc in docs])
    return context