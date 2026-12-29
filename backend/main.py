from dotenv import load_dotenv
from fastapi import FastAPI

from ai.graph import graph
from backend.models.chatResponse import ChatResponse
from backend.models.message import Message

load_dotenv()
app = FastAPI()


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/chat")
def post_chat(message: Message) -> ChatResponse:
    config = {"configurable": {"thread_id": message.session_id}}
    state = graph.invoke({"messages": [("user", message.message)]}, config)
    return ChatResponse(
        answer=state["messages"][-1].text,
        sources=state["sources"],
        mode=state["mode"],
    )
