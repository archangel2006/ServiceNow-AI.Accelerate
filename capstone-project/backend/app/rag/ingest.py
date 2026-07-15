import pdfplumber
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.schema import Document
from app.config import settings

# ingest: extract raw text from a filing / transcript PDF --------------------
def extract_text(pdf_path: str) -> str:
    with pdfplumber.open(pdf_path) as pdf:
        return "\n".join(page.extract_text() or "" for page in pdf.pages)


# ingest: chunk + embed a document, then add it to the FAISS index -----------
def ingest_document(pdf_path: str, source_label: str):
    text = extract_text(pdf_path)
    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    chunks = splitter.split_text(text)
    docs = [Document(page_content=c, metadata={"source": source_label}) for c in chunks]

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    store = FAISS.from_documents(docs, embeddings)
    store.save_local(settings.vector_store_path)