from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.database import get_db
from app.schemas.retro import (
    CreateCardRequest,
    CreateRetroRequest,
    RetroCardResponse,
    RetroSessionResponse,
    UpdateRetroRequest,
    VoteRequest,
    VoteResponse,
)
from app.services import retro_service

router = APIRouter(prefix="/api/retros", tags=["retros"])


@router.post("", response_model=RetroSessionResponse, status_code=201)
async def create_retro(body: CreateRetroRequest) -> RetroSessionResponse:
    """Create a new retro session linked to a sprint."""
    async with get_db() as db:
        try:
            session = await retro_service.create_session(
                db, body.sprint_id, body.name
            )
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    return RetroSessionResponse(**session, cards=[])


@router.get("/{retro_id}", response_model=RetroSessionResponse)
async def get_retro(retro_id: str) -> RetroSessionResponse:
    """Get a retro session with its cards and sprint context."""
    async with get_db() as db:
        session = await retro_service.get_session(db, retro_id)
        if not session:
            raise HTTPException(status_code=404, detail="Retro session not found.")

        cards = await retro_service.get_cards(db, retro_id)

    card_responses = [RetroCardResponse(**c) for c in cards]
    return RetroSessionResponse(**session, cards=card_responses)


@router.patch("/{retro_id}", response_model=RetroSessionResponse)
async def update_retro(retro_id: str, body: UpdateRetroRequest) -> RetroSessionResponse:
    """Update retro session status (draft -> active -> completed)."""
    async with get_db() as db:
        try:
            session = await retro_service.update_session_status(
                db, retro_id, body.status
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        if not session:
            raise HTTPException(status_code=404, detail="Retro session not found.")

        cards = await retro_service.get_cards(db, retro_id)

    card_responses = [RetroCardResponse(**c) for c in cards]
    return RetroSessionResponse(**session, cards=card_responses)


@router.post(
    "/{retro_id}/cards", response_model=RetroCardResponse, status_code=201
)
async def create_card(retro_id: str, body: CreateCardRequest) -> RetroCardResponse:
    """Submit a retro card."""
    async with get_db() as db:
        try:
            card = await retro_service.create_card(
                db, retro_id, body.category, body.content, body.author_name
            )
        except ValueError as exc:
            status = 404 if "not found" in str(exc) else 400
            raise HTTPException(status_code=status, detail=str(exc)) from exc

    return RetroCardResponse(**card)


@router.post(
    "/{retro_id}/cards/{card_id}/vote",
    response_model=VoteResponse,
    status_code=201,
)
async def vote_on_card(
    retro_id: str, card_id: str, body: VoteRequest
) -> VoteResponse:
    """Vote on a retro card. One vote per voter per card."""
    async with get_db() as db:
        try:
            result = await retro_service.vote_on_card(db, card_id, body.voter_name)
        except ValueError as exc:
            if "not found" in str(exc):
                raise HTTPException(status_code=404, detail=str(exc)) from exc
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    return VoteResponse(**result)
