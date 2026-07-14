"""Slack bot webhook endpoints."""

import json
from urllib.parse import parse_qs

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from api_gateway.database import get_db
from api_gateway.services.slack_bot import SlackBotService

router = APIRouter(prefix="/api/v1/slack", tags=["slack"])


@router.post("/events")
async def slack_events(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> dict:
    body = await request.body()
    timestamp = request.headers.get("X-Slack-Request-Timestamp", "")
    signature = request.headers.get("X-Slack-Signature", "")

    bot = SlackBotService(db)
    if not bot.verify_signature(timestamp=timestamp, signature=signature, body=body):
        raise HTTPException(status_code=401, detail="Invalid Slack signature")

    payload = json.loads(body)
    return await bot.handle_event(payload)


@router.post("/commands")
async def slack_commands(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> dict:
    body = await request.body()
    timestamp = request.headers.get("X-Slack-Request-Timestamp", "")
    signature = request.headers.get("X-Slack-Signature", "")

    bot = SlackBotService(db)
    if not bot.verify_signature(timestamp=timestamp, signature=signature, body=body):
        raise HTTPException(status_code=401, detail="Invalid Slack signature")

    parsed = parse_qs(body.decode("utf-8"))
    form = {k: v[0] if v else "" for k, v in parsed.items()}
    return await bot.handle_slash_command(form)
