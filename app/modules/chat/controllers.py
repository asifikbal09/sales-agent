
from fastapi import APIRouter

from app.integrations.llm.base import ChatMessage
from app.integrations.llm.dependencies import LLMDep
from app.modules.chat.schemas import ChatRequest, ChatResponse

router = APIRouter(prefix="/chat", tags=["chat"])

@router.get("/basic")
async def basic_chat(llm:LLMDep)-> dict[str, str]:
    message = [
        ChatMessage(role="user", content="Say hello to kinlo's customers in one sentence.")
    ]
    reply = await llm.chat(system="", messages=message)
    return {"response": reply}


@router.post("/user", response_model=ChatResponse)
async def user_call(data: ChatRequest, llm:LLMDep)-> ChatResponse:
    message = [
        ChatMessage(role="user", content=data.content)
    ]
    reply = await llm.chat(system="", messages=message)
    return ChatResponse(reply=reply)