from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from google import genai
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


class ChatRequest(BaseModel):
    message: str


@app.get("/")
def read_root():
    return {"status": "ok", "project": "Agentx-AI"}


@app.post("/chat")
def chat_endpoint(request: ChatRequest):
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=request.message,
        )
        return {
            "reply": response.text,
            "status": "processed",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    