from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from langchain_community.embeddings import FakeEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from support_agent.config import settings

KB_DIR = Path(__file__).parent / "knowledge_base"


def _load_kb() -> list[Document]:
    docs: list[Document] = []
    md_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[("#", "topic"), ("##", "question")]
    )
    char_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=80)

    for md_file in sorted(KB_DIR.glob("*.md")):
        text = md_file.read_text(encoding="utf-8")
        header_chunks = md_splitter.split_text(text)
        for chunk in header_chunks:
            chunk.metadata["source"] = md_file.name
            for sub in char_splitter.split_documents([chunk]):
                docs.append(sub)
    return docs


def _get_embeddings():
    """Try real local embeddings; fall back to deterministic fakes for offline runs."""
    try:
        from langchain_community.embeddings import HuggingFaceEmbeddings

        return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    except Exception:
        return FakeEmbeddings(size=384)


@lru_cache(maxsize=1)
def get_retriever():
    docs = _load_kb()
    vs = Chroma.from_documents(
        documents=docs,
        embedding=_get_embeddings(),
        collection_name="support_kb",
    )
    return vs.as_retriever(search_kwargs={"k": settings.kb_top_k})


def search_kb(query: str) -> list[Document]:
    return get_retriever().invoke(query)
