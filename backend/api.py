from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from agent import agent, list_videos, make_description, make_tags

app = FastAPI()


class Question(BaseModel):
    question: str

class Video(BaseModel):
    video: str

# Lista över alla videor
@app.get("/videos")
def videos():
    return list_videos()

# Fråga till agenten
@app.post("/chat")
def chat(body: Question):
    return {"answer": agent.run_sync(body.question).output}

# LLM-generated code
# Skapa beskrivning, samt taggar för videon
@app.post("/metadata")
def metadata(body: Video):
    if body.video not in list_videos():
        raise HTTPException(status_code=404, detail="Videon är inte tillgänglig.")
    return {
        "description": make_description(body.video),
        "tags": make_tags(body.video),
    }