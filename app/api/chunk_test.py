from chonkie import RecursiveChunker;
from pathlib import Path;

chunker = RecursiveChunker(
    tokenizer="word",
    chunk_size=250,
    min_characters_per_chunk=25,
);

text = Path(__file__).with_name("report.md").read_text(encoding="utf-8");
chunks = chunker.chunk(text);

print(f"Chonkie has chunked {len(chunks)} chunks");

for i, chunk in enumerate(chunks, start=1):
    print(f"Chunk {i}: {chunk.text}")