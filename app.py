import asyncio
import os
from typing import Optional

import discord
from discord.ext import commands
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI(title="Discord Guild Manager")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

intents = discord.Intents.default()
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)
bot_task: Optional[asyncio.Task] = None
active_job: Optional[asyncio.Task] = None


class TargetGuildRequest(BaseModel):
    guild_id: int
    confirm_guild_name: str
    channel_prefix: str = "channel"
    channel_count: int = 0
    role_name: str = ""
    role_count: int = 0
    delete_channels: bool = False
    delete_roles: bool = False


async def _validate_guild(guild_id: int, confirm_name: str) -> discord.Guild:
    if not bot.is_ready():
        raise HTTPException(status_code=400, detail="البوت غير متصل بعد.")
    guild = bot.get_guild(guild_id)
    if guild is None:
        raise HTTPException(status_code=404, detail="السيرفر غير موجود أو البوت ليس عضواً فيه.")
    if guild.name != confirm_name:
        raise HTTPException(status_code=400, detail="اسم السيرفر لا يطابق التأكيد.")
    return guild


async def _run_guild_operations(guild: discord.Guild, req: TargetGuildRequest) -> dict:
    summary = {
        "deleted_channels": 0,
        "deleted_roles": 0,
        "created_channels": 0,
        "created_roles": 0,
    }

    if req.delete_channels:
        for ch in list(guild.channels):
            try:
                await ch.delete()
                summary["deleted_channels"] += 1
                await asyncio.sleep(0.35)
            except discord.HTTPException:
                continue

    if req.delete_roles:
        bot_member = guild.me
        for role in list(guild.roles):
            if role.is_default() or role.managed:
                continue
            if bot_member and role >= bot_member.top_role:
                continue
            try:
                await role.delete()
                summary["deleted_roles"] += 1
                await asyncio.sleep(0.35)
            except discord.HTTPException:
                continue

    for i in range(max(0, min(req.channel_count, 50))):
        try:
            await guild.create_text_channel(f"{req.channel_prefix}-{i + 1}")
            summary["created_channels"] += 1
            await asyncio.sleep(0.35)
        except discord.HTTPException:
            continue

    if req.role_name.strip():
        for i in range(max(0, min(req.role_count, 50))):
            try:
                name = req.role_name.strip() if req.role_count == 1 else f"{req.role_name.strip()}-{i + 1}"
                await guild.create_role(name=name)
                summary["created_roles"] += 1
                await asyncio.sleep(0.35)
            except discord.HTTPException:
                continue

    return summary


@app.on_event("startup")
async def on_startup():
    global bot_task
    token = os.getenv("DISCORD_BOT_TOKEN", "").strip()
    if token:
        bot_task = asyncio.create_task(bot.start(token))


@app.on_event("shutdown")
async def on_shutdown():
    if not bot.is_closed():
        await bot.close()
    if bot_task:
        bot_task.cancel()


@app.get("/")
def serve_ui():
    return FileResponse("public/index.html")


@app.get("/status")
def status():
    return {
        "ready": bot.is_ready(),
        "user": str(bot.user) if bot.user else None,
        "guilds": [{"id": g.id, "name": g.name} for g in bot.guilds],
    }


@app.post("/execute")
async def execute_action(req: TargetGuildRequest):
    global active_job
    if active_job and not active_job.done():
        raise HTTPException(status_code=409, detail="توجد عملية جارية بالفعل.")

    guild = await _validate_guild(req.guild_id, req.confirm_guild_name)
    active_job = asyncio.create_task(_run_guild_operations(guild, req))
    result = await active_job
    return {"status": "completed", "guild_id": guild.id, "summary": result}
