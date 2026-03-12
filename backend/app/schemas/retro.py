from __future__ import annotations

from pydantic import BaseModel, Field


class CreateRetroRequest(BaseModel):
    sprint_id: str
    name: str = Field(min_length=1, max_length=200)


class UpdateRetroRequest(BaseModel):
    status: str = Field(pattern=r"^(draft|active|completed)$")


class CreateCardRequest(BaseModel):
    category: str = Field(pattern=r"^(victories|casualties|reconnaissance)$")
    content: str = Field(min_length=1, max_length=2000)
    author_name: str | None = None


class VoteRequest(BaseModel):
    voter_name: str = Field(min_length=1, max_length=100)


class RetroCardResponse(BaseModel):
    id: str
    retro_id: str
    category: str
    content: str
    author_name: str | None = None
    votes: int
    created_at: str


class RetroSessionResponse(BaseModel):
    id: str
    sprint_id: str
    name: str
    status: str
    created_at: str
    completed_at: str | None = None
    cards: list[RetroCardResponse] = []


class VoteResponse(BaseModel):
    card_id: str
    votes: int
