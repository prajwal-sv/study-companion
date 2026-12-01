from backend.features.library.service import chunk_pages


# A short page gives exactly one chunk, and keeps its page number
def test_short_page_is_one_chunk():
    chunks = chunk_pages([{"page": 4, "text": "hello world"}])
    assert chunks == [{"page": 4, "text": "hello world"}]


# A long page is split in several chunks and each chunk is at most 300 words
def test_long_page_is_split():
    text = " ".join(f"w{i}" for i in range(700))
    chunks = chunk_pages([{"page": 1, "text": text}])
    assert len(chunks) == 3
    assert all(len(c["text"].split()) <= 300 for c in chunks)


# The end of one chunk is repeated at the start of the next (the overlap)
def test_chunks_overlap():
    text = " ".join(f"w{i}" for i in range(700))
    chunks = chunk_pages([{"page": 1, "text": text}])
    end_of_first = chunks[0]["text"].split()[-50:]
    start_of_second = chunks[1]["text"].split()[:50]
    assert end_of_first == start_of_second


# No pages means no chunks
def test_no_pages():
    assert chunk_pages([]) == []