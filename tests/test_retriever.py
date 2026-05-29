from __future__ import annotations

import pytest

from support_agent.retriever import search_kb


@pytest.mark.skip(reason="requires embedding model or fake embeddings; run manually")
def test_search_kb_returns_docs():
    docs = search_kb("how do refunds work")
    assert len(docs) > 0
