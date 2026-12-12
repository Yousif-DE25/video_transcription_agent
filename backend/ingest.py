import os
from pathlib import Path
import lancedb
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_API_KEY"),
)

def split_text(text, size=1500, overlap=200):
    """Dela upp texten i överlappande chunks."""
    return [text[i:i + size] for i in range(0, len(text), size - overlap)]

def embed(texts, input_type):
    """input_type är 'passage' för dokument och 'query' för frågor."""
    response = client.embeddings.create(
        model="nvidia/nemotron-3.5-embed-1b",
        input=texts,
        extra_body={"input_type": input_type},
    )
    return [item.embedding for item in response.data]

# LLM-generated code
def ingest():
    rows = []
    for file in Path("data").glob("*.md"):
        for chunk in split_text(file.read_text(encoding="utf-8")):
            rows.append({"video": file.stem, "text": chunk})

    # skickar 50 "chunks" till embed funktionen(per anrop)
    for i in range(0, len(rows), 50):
        batch = rows[i:i + 50]
        vectors = embed([row["text"] for row in batch], "passage")
        for row, vector in zip(batch, vectors):
            row["vector"] = vector

    db = lancedb.connect("lancedb")
    db.create_table("transcripts", data=rows, mode="overwrite")
    print(f"Saved {len(rows)} chunks")

if __name__ == "__main__":
    ingest()