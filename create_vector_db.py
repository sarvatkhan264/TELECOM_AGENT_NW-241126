from document_loader import load_word_document

from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_huggingface import HuggingFaceEmbeddings

from langchain_chroma import Chroma


# ==========================================
# 1. Load Telecom Document
# ==========================================

file_path = "documents/telecom_knowledge.docx"

text = load_word_document(file_path)

print("Document loaded successfully!")

# ==========================================
# 2. Create Chunks
# ==========================================

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100
)

chunks = text_splitter.create_documents([text])

print("Total chunks:", len(chunks))


# ==========================================
# 3. Create Embedding Model
# ==========================================

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

print("Embedding model loaded successfully!")


# ==========================================
# 4. Create Chroma Vector Database
# ==========================================

vector_db = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory="vectorstore"
)


# ==========================================
# 5. Confirmation
# ==========================================

print("\n==========================================")
print("Vector database created successfully!")
print("==========================================")

print("Stored documents:", len(chunks))
print("Database location: vectorstore/")