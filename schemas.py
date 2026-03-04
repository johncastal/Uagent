from pydantic import BaseModel, Field
from typing import List, Optional

class CriticEvaluation(BaseModel):
    """
    Schema for the Critic node to evaluate the drafted response.
    The LLM will read the 'description' fields to understand how to fill this out.
    """
    
    is_complete: bool = Field(
        description="True if the drafted answer fully and accurately addresses the user's original prompt. False if it is incomplete, hallucinates, or needs more data."
    )
    
    reasoning: str = Field(
        description="A brief explanation of why the draft was marked as complete or incomplete. Be harsh but fair."
    )
    
    missing_information: Optional[List[str]] = Field(
        default_factory=list,
        description="If is_complete is False, list 1 to 3 specific pieces of information the agent needs to search for next. If True, leave empty."
    )