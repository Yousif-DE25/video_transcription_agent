import os
import lancedb
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

from ingest import embed  # laddar .env

# Chattmodellen hos NVIDIA
model = OpenAIChatModel(
    "nvidia/nemotron-3.5-lightning-30b-a3b",
    provider=OpenAIProvider(
        base_url="https://integrate.api.nvidia.com/v1",
        api_key=os.getenv("NVIDIA_API_KEY"),
    ),
)

# Agentens instruktioner
agent = Agent(
    model,
    instructions=(
        "You answer questions about a YouTuber's videos. "
        "Always search the transcripts first and answer only from them. "
        "Name the video you used. If the answer is not there, say so. "
        "Reply in the same language as the question."
    ),
)

# Verktyget som agenten använder för att söka
@agent.tool_plain
# LLM-generated code
def search_transcripts(query: str) -> list[dict]:
    """Sök i video-transkripten efter relevanta passager."""
    table = lancedb.connect("lancedb").open_table("transcripts")
    vector = embed([query], "query")[0]  # gör frågan till en vektor
    hits = table.search(vector).limit(5).to_list()  # de 5 närmaste bitarna
    return [{"video": hit["video"], "text": hit["text"]} for hit in hits]

# Verktyg som listar alla videor i databasen
@agent.tool_plain
def list_videos() -> list[str]:
    """Lista namnen på alla videor som har ett transkript."""
    table = lancedb.connect("lancedb").open_table("transcripts")
    videos = table.to_arrow()["video"].to_pylist()
    return sorted(set(videos)) 

# Egen agent utan verktyg, skriver YouTube-texter
writer = Agent(model, instructions="You write YouTube " \
    "metadata based only on the transcript.")

# LLM-generated code
def read_transcript(video: str) -> str:
    """Läs hela transkriptet för en video."""
    with open(f"data/{video}.md", encoding="utf-8") as file:
        return file.read()

# LLM-generated code
def make_description(video: str) -> str:
    """Skapa en kort beskrivning av videon."""
    prompt = f"Write a short YouTube description for this video:\n{read_transcript(video)}"
    return writer.run_sync(prompt).output

# LLM-generated code
def make_tags(video: str) -> str:
    """Skapa taggar och max 400 tecken."""
    prompt = (
        "Write 30 short YouTube tags (1-2 words each) for this video, "
        f"comma separated, and nothing else:\n{read_transcript(video)}"
    )
    tags = writer.run_sync(prompt).output.split(",")
    result = ""
# Lägger till en tagg i taget, under 400 tecken
    for tag in tags:
        new_result = f"{result}, {tag.strip()}" if result else tag.strip()
        if len(new_result) > 400:
            break
        result = new_result
    return result

# För att testa
if __name__ == "__main__":
    question = input("Fråga: ")
    print(agent.run_sync(question).output)