# video_transcription_agent
Kunna ställa frågor om videorna utan att titta igenom de

# Transkriberingsassistenten

En RAG-app som låter tittare ställa frågor om videor från en data ingenjör, som hjälper data ingenjören att skapa beskrivning och taggar till sina videor.

**Live-version:** <t-s-a-f-chengxeceed7bmhp.swedencentral-01.azurewebsites.net>

## Skärmbilder

![Chatt](docs/chatt.png)
![Beskrivning och taggar](docs/metadata.png)
![Kanban-tavla](docs/kanban.png)

## Vad appen gör

- **Chatt:** Man ställer en fråga och en agent söker i videornas transkript och svarar utifrån dem. Finns svaret inte i videorna säger agenten det i stället för att gissa. Chatten kommer ihåg de senaste meddelandena, följdfrågor fungerar alltså.
- **Beskrivning och taggar:** Man väljer en video och får en text-beskrivning samt 20–50 kommaseparerade taggar på max 400 tecken, redo att klistras in.

## Så fungerar det

1. `ingest.py` delar upp transkripten i bitar om 1500 tecken, gör om dem till vektorer med en embedding-modell och sparar dem i **LanceDB**.
2. En **PydanticAI**-agent har ett verktyg som gör frågan till en vektor och hämtar de fem mest lika "chunks". En LLM skriver svaret utifrån dem.
3. **FastAPI** erbjuder endpoints för frontend: `/videos`, `/chat` och `/metadata`.
4. **Streamlit** visar chatten och sidan för beskrivning och taggar.
5. Allt körs i **Docker** och är driftsatt på **Azure**.

```
Streamlit  →  FastAPI  →  PydanticAI-agent  →  LanceDB
                                  ↓
                            NVIDIA-modeller
```

## Teknik

| Del | Verktyg |
|---|---|
| Språkmodell och embeddings | NVIDIA API (`nemotron-3.5-lightning-30b-a3b`, `nemotron-3.5-embed-1b`) |
| Agent | PydanticAI |
| Vektordatabas | LanceDB |
| Backend | FastAPI |
| Frontend | Streamlit |
| Containers | Docker och Docker Compose |
| CI/CD | GitHub Actions |
| Moln | Azure Web Apps och Azure Container Registry |

## Köra lokalt

Krav: Python, [uv](https://docs.astral.sh/uv/) och en API-nyckel från [build.nvidia.com](https://build.nvidia.com/).

```bash
git clone <https://github.com/Yousif-DE25/video_transcription_agent.git>
cd video_transcription_agent
uv sync
```

Skapa en fil `.env` i projektets rot:

```
NVIDIA_API_KEY=din-nyckel
```

Läs in transkripten:

```bash
uv run python backend/ingest.py
```

Starta backend och frontend i varsin terminal:

```bash
uv run uvicorn api:app --reload --app-dir backend
uv run streamlit run frontend/app.py
```

Eller med Docker:

```bash
docker compose up --build
```

Appen öppnas på `http://localhost:8501`.

## Projektstruktur

```
backend/
  ingest.py   # läser in och lagrar transkripten
  agent.py    # agenten, videolista, beskrivning och taggar
  api.py      # FastAPI-endpoints
frontend/
  app.py      # Streamlit-gränssnitt
data/         # transkripten
Dockerfile
docker-compose.yml
.github/workflows/ci.yml
```

## CI/CD

Vid varje pull request till `main` bygger GitHub Actions imagen för att kontrollera att allt fungerar. När något mergas till `main` bygger och pushar den även imagerna till Azure Container Registry, och Azure uppdaterar apparna automatiskt.

## Arbetssätt

Jag har jobbat ensam med samma arbetssätt som i ett team:

- Varje uppgift är ett **issue** på en **kanban-tavla** (Todo, In Progress, Done).
- Varje issue har en egen **branch**.
- Ändringar går in i `main` via **pull requests**, som stänger issuet när de mergas.
- CI måste vara grön innan jag mergar.

## Om AI-hjälp

AI:n Claude har använts som stöd för kod, felsökning och förklaringar. Kod som är AI-genererad är markerad med en kommentar i filerna. Jag har gått igenom och förstår koden.

## Begränsningar och framtida arbete

- Beskrivningar och taggar bör läsas igenom av data ingenjören innan de publiceras, eftersom språkmodellen ibland missar facktermer.
- Agenten svarar bara utifrån transkripten och kan alltså inte svara på allt.
- Framtida förbättringar: prompt-versionering, loggning och utvärdering med Logfire (LLM-judge), samt källhänvisning med tidsstämplar i svaren.