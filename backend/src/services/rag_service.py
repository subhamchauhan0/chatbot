import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

from fastapi import HTTPException, UploadFile
from langchain_community.document_loaders import (
    Docx2txtLoader,
    PyPDFLoader,
    TextLoader,
    UnstructuredMarkdownLoader,
)
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from ..config import settings


# rag function
_embedding: HuggingFaceEmbeddings | None = None
_thread_retrievers: dict[str, Any] = {}
_thread_metadata: dict[str, dict] = {}


def get_embedding() -> HuggingFaceEmbeddings:
    """Lazily initialize and return the sentence-transformer embedding model."""
    global _embedding
    if _embedding is None:
        _embedding = HuggingFaceEmbeddings(model_name=settings.embedding_model)
    return _embedding


def _load_documents(suffix: str, file_path: str):
    match suffix.lower():
        case ".pdf":
            return PyPDFLoader(file_path).load()
        case ".doc" | ".docx":
            return Docx2txtLoader(file_path).load()
        case ".txt":
            return TextLoader(file_path, encoding="utf-8").load()
        case ".md":
            return UnstructuredMarkdownLoader(file_path, mode="single").load()
        case _:
            return None


def _thread_index_dir(thread_id: str) -> Path:
    safe_id = Path(thread_id).name
    return settings.faiss_dir / safe_id


def delete_thread_index(thread_id: str) -> None:
    """Remove cached and persisted FAISS index/metadata for a deleted thread."""
    import shutil

    _thread_retrievers.pop(thread_id, None)
    _thread_metadata.pop(thread_id, None)
    index_dir = _thread_index_dir(thread_id)
    if index_dir.exists():
        shutil.rmtree(index_dir, ignore_errors=True)


def get_thread_metadata(thread_id: str) -> dict | None:
    """Return cached or persisted document metadata for a thread."""
    if thread_id in _thread_metadata:
        return _thread_metadata[thread_id]

    meta_path = _thread_index_dir(thread_id) / "metadata.json"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        _thread_metadata[thread_id] = meta
        return meta
    return None


def get_thread_retriever(thread_id: str):
    """Return cached or persisted FAISS retriever for a thread."""
    if thread_id in _thread_retrievers:
        return _thread_retrievers[thread_id]

    index_dir = _thread_index_dir(thread_id)
    if (index_dir / "index.faiss").exists():
        vector_store = FAISS.load_local(
            str(index_dir),
            get_embedding(),
            allow_dangerous_deserialization=True,
        )
        retriever = vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 4},
        )
        _thread_retrievers[thread_id] = retriever
        return retriever
    return None


async def index_uploaded_document(file: UploadFile, thread_id: str, content: bytes) -> dict:
    """Parse, chunk, index, and persist an uploaded document for the given thread."""
    filename = file.filename or "upload.pdf"
    suffix = Path(filename).suffix.lower() or ".pdf"

    with NamedTemporaryFile(suffix=suffix) as uploaded_file:
        # write content to the uploaded file
        uploaded_file.write(content)
        # make sure file is stored in memory before reading
        uploaded_file.flush()
        docs = _load_documents(suffix, uploaded_file.name)

    if docs is None:
        raise HTTPException(status_code=400, detail="Unsupported file format.")

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    chunks = splitter.split_documents(docs)
    if not chunks:
        raise HTTPException(status_code=400, detail="No readable text found in document.")

    vector_store = FAISS.from_documents(chunks, embedding=get_embedding())
    index_dir = _thread_index_dir(thread_id)
    index_dir.mkdir(parents=True, exist_ok=True)
    vector_store.save_local(str(index_dir))

    metadata = {
        "filename": filename,
        "filesize": len(content),
        "chunksize": len(chunks),
    }
    (index_dir / "metadata.json").write_text(
        json.dumps(metadata),
        encoding="utf-8",
    )

    _thread_retrievers[thread_id] = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 4},
    )
    _thread_metadata[thread_id] = metadata

    return {
        "thread_id": thread_id,
        "thread_metadata": metadata,
    }
