"""Module 03: the Gear Guide chat. The website sends a message, a model
answers.
The model has no shop knowledge yet. It gets that in Modules 05 and 06.
"""

import openai
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from .. import config
from ..foundry import openai_client
from ..prompts import GEAR_GUIDE_PROMPT

router = APIRouter(prefix="/api", tags=["chat"])
FEATURES = ["chat"] # this line unlocks the chat on the website
INSTRUCTIONS = GEAR_GUIDE_PROMPT
class ChatRequest(BaseModel):
    message: str
    conversation_id: str | None = None

@router.post("/chat")
def chat(request: ChatRequest) -> dict:
     #The id of the last answer. With it, the model remembers the conversation.
     # The first message has no id yet, so we only send it when we have, this was the cause of the previouse error in the app
    memory = {}
    if request.conversation_id:
        memory["previous_response_id"] = request.conversation_id
    try: 
        response = openai_client().responses.create(
            model=config.MODEL_DEPLOYMENT_NAME,
            instructions=INSTRUCTIONS,
            input=request.message,
            **memory,
        )
    except openai.RateLimitError:
        raise HTTPException(429, "Too many requests for this deployment. Wait a moments and try again.")
    except openai.NotFoundError:
        raise HTTPException(502, f"Foundry has no deployment called '{config.MODEL_DEPLOYMENT_NAME}'. Check MODEL_DEPLOYMENT_NAME in .env file")
    except (openai.AuthenticationError, openai.PermissionDeniedError):
        raise HTTPException(502, "Foundry refused the sign-in. Run 'az login' and check your role on the Foundry resource.")
    except (openai.APIConnectionError, RuntimeError) as error:
        raise HTTPException(502, f"Cannot reach the Foundry project. Check AZURE_AI_PROJECT_ENDPOINT in .env file. ({error})")
    return {"reply": response.output_text, "conversation_id": response.id, "citations": []}