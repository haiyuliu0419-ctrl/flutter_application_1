import os, requests
from fastapi import APIRouter
from pydantic import BaseModel
from dotenv import load_dotenv
from app.services.prompts import CRISPE_PROMPT

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

router = APIRouter(prefix="/api/v1", tags=["chat"])

class ChatReq(BaseModel):
    user_input: str
    history: list[dict] = []   # [{"role":"user|assistant","content":"..."}]

@router.post("/chat")
def chat(req: ChatReq):
    if not OPENAI_API_KEY:
        return {"reply": "Server misconfiguration: missing OPENAI_API_KEY"}

    messages = [{"role": "system", "content": CRISPE_PROMPT}]
    for m in req.history:
        role = m.get("role")
        content = (m.get("content") or "").strip()
        if role in ("user", "assistant") and content:
            messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": req.user_input})

    resp = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {OPENAI_API_KEY}",
                 "Content-Type": "application/json"},
        json={"model": "gpt-4o-mini", "messages": messages, "temperature": 0.4},
        timeout=60,
    )
    if resp.status_code != 200:
        return {"reply": f"Upstream error {resp.status_code}: {resp.text}"}

    data = resp.json()
    reply = data["choices"][0]["message"]["content"].strip()
    return {"reply": reply}
