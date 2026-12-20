import os
from typing import Dict, List

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from google import genai
from google.genai import types
from pydantic import BaseModel

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
  raise RuntimeError("GEMINI_API_KEY .env file mein nahi mili!")

client = genai.Client(api_key=api_key)

app = FastAPI(title="Agentx-AI Backend")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory chat history (har session_id ke liye conversation store karega)
chat_sessions: Dict[str, List[types.Content]] = {}

MODEL_NAME = "gemini-3.5-flash-lite"


class ChatRequest(BaseModel):
  message: str
  session_id: str = "default"


class ClearRequest(BaseModel):
  session_id: str = "default"


@app.get("/")
def read_root():
  return {"status": "ok", "project": "Agentx-AI"}


@app.post("/chat")
def chat_endpoint(request: ChatRequest):
  user_message = request.message.strip()
  if not user_message:
    raise HTTPException(status_code=400, detail="Message empty nahi ho sakta.")

  history = chat_sessions.setdefault(request.session_id, [])

  # User ka naya message history mein add karo
  history.append(
      types.Content(
          role="user",
          parts=[types.Part.from_text(text=user_message)],
      )
  )

  try:
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=history,
    )
    reply_text = response.text or "Mujhe iska response nahi mila."

    # Model ka reply bhi history mein save karo
    history.append(
        types.Content(
            role="model",
            parts=[types.Part.from_text(text=reply_text)],
        )
    )

    return {
        "reply": reply_text,
        "status": "processed",
        "session_id": request.session_id,
    }
  except Exception as e:
    # Error aaye toh last user message history se hata do taaki history clean rahe
    if history and history[-1].role == "user":
      history.pop()
    raise HTTPException(status_code=500, detail=str(e))


@app.post("/clear")
def clear_chat(request: ClearRequest):
  chat_sessions.pop(request.session_id, None)
  return {"status": "cleared", "session_id": request.session_id}