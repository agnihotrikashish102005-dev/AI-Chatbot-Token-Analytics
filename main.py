import os
import time
from fastapi import FastAPI, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from dotenv import load_dotenv
from groq import Groq
from sqlalchemy.orm import Session
from sqlalchemy import func

from db import Base, engine, get_db
from models import UsageLog
from pricing import calculate_cost, estimate_tokens

# .env file se GROQ_API_KEY load karo
load_dotenv()

app = FastAPI(title="Simple Async Chatbot")

# Groq client - is client se hum LLM ko call karenge
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# App start hote hi usage_logs table (agar nahi hai to) create ho jaayegi
Base.metadata.create_all(bind=engine)

# static folder serve karo (frontend HTML/JS/CSS)
app.mount("/static", StaticFiles(directory="static"), name="static")


# Request body ka shape define karna - Pydantic se validation free milti hai
class ChatRequest(BaseModel):
    message: str


@app.get("/")
async def home():
    # frontend page return karo - isi page mein chat + analytics dono hain
    return FileResponse("static/index.html")


@app.post("/chat")
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Non-streaming version - poora response ek saath aayega.
    async def hone ki wajah se, jab tak Groq se response aa raha hai,
    server doosre users ke requests bhi handle kar sakta hai.
    """
    start_time = time.time()

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": request.message}],
    )
    reply = response.choices[0].message.content

    elapsed_ms = (time.time() - start_time) * 1000

    # Groq ka response object exact token counts deta hai - koi guess nahi karna padta
    input_tokens = response.usage.prompt_tokens
    output_tokens = response.usage.completion_tokens
    cost = calculate_cost(input_tokens, output_tokens)

    log = UsageLog(
        endpoint="chat",
        message=request.message[:200],
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        is_estimated=False,
        response_time_ms=round(elapsed_ms, 2),
        estimated_cost_usd=cost,
    )
    db.add(log)
    db.commit()

    return {"reply": reply}


@app.post("/chat-stream")
async def chat_stream(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Streaming version - response word-by-word aata hai, jaise ChatGPT me.
    Ye WSGI me possible nahi hai - ASGI ki wajah se hi ye kaam karta hai.

    NOTE: Streaming mein Groq exact token count nahi deta (jab tak stream chal
    raha hai), isliye yahan tokens ESTIMATE kiye jaate hain (word count se).
    Exact count chahiye to /chat (non-streaming) endpoint use karo.
    """
    start_time = time.time()

    async def event_generator():
        full_reply = ""
        stream = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[{"role": "user", "content": request.message}],
            stream=True,
        )
        for chunk in stream:
            token = chunk.choices[0].delta.content
            if token:
                full_reply += token
                yield token

        # Streaming khatam hone ke baad hi log karte hain (poora reply mil gaya)
        elapsed_ms = (time.time() - start_time) * 1000
        input_tokens = estimate_tokens(request.message)
        output_tokens = estimate_tokens(full_reply)
        cost = calculate_cost(input_tokens, output_tokens)

        log = UsageLog(
            endpoint="chat-stream",
            message=request.message[:200],
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            is_estimated=True,
            response_time_ms=round(elapsed_ms, 2),
            estimated_cost_usd=cost,
        )
        db.add(log)
        db.commit()

    return StreamingResponse(event_generator(), media_type="text/plain")


@app.get("/analytics")
async def analytics(db: Session = Depends(get_db)):
    """
    Saari saved queries se summary nikaalta hai:
    total queries, total tokens, total estimated cost, average response time
    """
    total_queries = db.query(UsageLog).count()

    if total_queries == 0:
        return {"total_queries": 0, "message": "Abhi tak koi query nahi hui"}

    total_input_tokens = db.query(func.sum(UsageLog.input_tokens)).scalar() or 0
    total_output_tokens = db.query(func.sum(UsageLog.output_tokens)).scalar() or 0
    total_cost = db.query(func.sum(UsageLog.estimated_cost_usd)).scalar() or 0
    avg_response_time = db.query(func.avg(UsageLog.response_time_ms)).scalar() or 0

    return {
        "total_queries": total_queries,
        "total_input_tokens": total_input_tokens,
        "total_output_tokens": total_output_tokens,
        "total_estimated_cost_usd": round(total_cost, 6),
        "avg_response_time_ms": round(avg_response_time, 2),
    }


@app.get("/analytics/recent")
async def recent_logs(limit: int = 10, db: Session = Depends(get_db)):
    """Sabse recent N queries dikhata hai (default 10), latest sabse upar"""
    logs = (
        db.query(UsageLog)
        .order_by(UsageLog.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": log.id,
            "endpoint": log.endpoint,
            "message": log.message,
            "input_tokens": log.input_tokens,
            "output_tokens": log.output_tokens,
            "is_estimated": log.is_estimated,
            "response_time_ms": log.response_time_ms,
            "estimated_cost_usd": log.estimated_cost_usd,
            "created_at": log.created_at.isoformat(),
        }
        for log in logs
    ]