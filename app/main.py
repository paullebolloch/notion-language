from fastapi import FastAPI, Request, Query, Depends, HTTPException
from fastapi.security import APIKeyHeader
from app.config import API_KEY
from app.notion import notion_health, add_study_session, get_flashcard, update_flashcard_stats, create_flashcard
from datetime import datetime
import random
import secrets
from typing import Optional

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def require_api_key(key: Optional[str] = Depends(api_key_header)):
    # Without a configured API_KEY, every request is refused
    if not API_KEY or not key or not secrets.compare_digest(key.encode(), API_KEY.encode()):
        raise HTTPException(status_code=401, detail="Unauthorized")

app = FastAPI(
    title="Notion Language Lab",
    dependencies=[Depends(require_api_key)],
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

# Health Check Endpoint
@app.get("/")
def home():
    return {"ok": True, "msg": "Server operational ✅"}

@app.get("/health/notion")
def health_notion():
    return notion_health()

# Basic Endpoints
@app.post("/timer/start")
def start_timer():
    start_time = datetime.utcnow().isoformat()
    add_study_session(start_time=start_time)
    return {"status": "started", "start_time": start_time}

@app.post("/timer/stop")
def stop_timer():
    end_time = datetime.utcnow().isoformat()
    add_study_session(end_time=end_time)
    return {"status": "stopped", "end_time": end_time}

@app.get("/flashcards/get")
def random_flashcard(request: Request, language: Optional[str] = Query(None, description="Language filter")):
    card = get_flashcard(language=language)
    
    print("DEBUG endpoint card:", card, flush=True)

    if "error" in card:
        return card  
    
    # Randomly decide to swap Front and Back
    if random.choice([True, False]):
        card["Front"], card["Back"] = card["Back"], card["Front"]
    
    return {
    "Front": card["Front"],
    "Back": card["Back"],
    "id": card["id"]
}

@app.post("/flashcards/update")
def update_flashcard(id: str = Query(...), success: bool = Query(...)):
    result = update_flashcard_stats(id, success)
    return result


@app.post("/flashcards/create")
def create_flashcard_endpoint(Front: str = Query(...), Back: str = Query(...), Language: str = Query(...)):
    result = create_flashcard(Front, Back, Language)
    return result

# Run the app
# uvicorn app.main:app --reload --port 8000 
# ngrok http 8000 (dans un autre terminal)
# source .venv/bin/activate