"""Structured output for the sharks.

Each shark returns EXACTLY this shape, so the UI can render one clean card per
shark instead of a wall of prose.
"""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class Verdict(BaseModel):
    shark: str = Field(description="the shark's name")
    stance: str = Field(description="INVEST or PASS")
    offer: Optional[str] = Field(
        default=None, description="an offer like 'Rs 50L for 10%', or null if passing")
    reasoning: str = Field(
        description="2-3 sentences justifying the stance, in the shark's own voice")


class PitchCheck(BaseModel):
    """The guardrail's verdict on whether the input is a real pitch at all."""
    is_pitch: bool = Field(
        description="true only if the text is a genuine startup or business pitch")
    reason: str = Field(
        description="one short sentence, addressed to the user, explaining the decision")
    tips: List[str] = Field(
        description="if not a pitch: up to 3 short things the user should include; else empty")
