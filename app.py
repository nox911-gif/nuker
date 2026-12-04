import asyncio
from typing import Any, Dict, List, Optional

import aiohttp
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

API_BASE = "https://discord.com/api/v10"

app = FastAPI(title="NOX NUKER")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class GuildQuery(BaseModel):
    token: str


class NukerRequest(BaseModel):
    token: str
    guild_id: str
    delete_all_channels: bool = False
    create_count: int = 0
    channel_name: str = "nox-nuker"
    channel_type: int = 0
    rename_channels: bool = False
    new_channel_name: str = ""
    rename_roles: bool = False
    new_role_name: str = ""


def _auth_headers(token: str) -> Dict[str, str]:
    clean = token.strip()
    if not clean:
        raise HTTPException(status_code=400, detail="التوكن مطلوب.")
    header_token = clean if clean.startswith(("Bot ", "Bearer ")) else f"Bot {clean}"
    return {
        "Authorization": header_token,
        "Content-Type": "application/json",
    }


async def _discord_req(
    session: aiohttp.ClientSession,
    method: str,
    path: str,
    headers: Dict[str, str],
    payload: Optional[Dict[str, Any]] = None,
) -> Any:
    url = f"{API_BASE}{path}"
    for _ in range(4):
        async with session.request(method, url, headers=headers, json=payload) as resp:
            if resp.status == 429:
                data = await resp.json(content_type=None)
                retry_after = float(data.get("retry_after", 1.0))
                await asyncio.sleep(min(retry_after, 10.0))
                continue
            if resp.status == 204:
                return None
            text = await resp.text()
            if resp.status >= 400:
                raise RuntimeError(f"Discord {resp.status}: {text}")
            return await resp.json(content_type=None) if text else None
    raise RuntimeError("تجاوز حد إعادة المحاولة بسبب Rate Limit.")


@app.get("/")
def serve_ui():
    return FileResponse("public/index.html")


@app.post("/api/guilds")
async def list_guilds(body: GuildQuery):
    headers = _auth_headers(body.token)
    async with aiohttp.ClientSession() as session:
        try:
            guilds: List[Dict[str, Any]] = await _discord_req(
                session, "GET", "/users/@me/guilds", headers
            )
        except RuntimeError as exc:
            raise HTTPException(status_code=401, detail=str(exc))
    return {
        "guilds": [
            {
                "id": str(g["id"]),
                "name": g.get("name", ""),
                "permissions": str(g.get("permissions", "0")),
            }
            for g in (guilds or [])
        ]
    }


@app.post("/api/run")
async def run_nox_nuker(req: NukerRequest):
    headers = _auth_headers(req.token)
    gid = req.guild_id.strip()
    if not gid:
        raise HTTPException(status_code=400, detail="معرف السيرفر Guild ID مطلوب.")

    report = {
        "deleted_channels": 0,
        "created_channels": 0,
        "renamed_channels": 0,
        "renamed_roles": 0,
        "errors": [],
    }

    async with aiohttp.ClientSession() as session:
        if req.delete_all_channels:
            try:
                channels = await _discord_req(session, "GET", f"/guilds/{gid}/channels", headers)
                for ch in channels or []:
                    try:
                        await _discord_req(session, "DELETE", f"/channels/{ch['id']}", headers)
                        report["deleted_channels"] += 1
                        await asyncio.sleep(0.25)
                    except Exception as exc:
                        report["errors"].append(f"حذف روم {ch.get('id')}: {exc}")
            except Exception as exc:
                report["errors"].append(f"جلب الرومات للحذف: {exc}")

        if req.create_count > 0:
            base_name = req.channel_name.strip() or "nox-nuker"
            for i in range(min(req.create_count, 100)):
                name = base_name if req.create_count == 1 else f"{base_name}-{i + 1}"
                try:
                    await _discord_req(
                        session,
                        "POST",
                        f"/guilds/{gid}/channels",
                        headers,
                        {"name": name, "type": req.channel_type},
                    )
                    report["created_channels"] += 1
                    await asyncio.sleep(0.25)
                except Exception as exc:
                    report["errors"].append(f"إنشاء روم {name}: {exc}")

        if req.rename_channels and req.new_channel_name.strip():
            target_name = req.new_channel_name.strip()
            try:
                channels = await _discord_req(session, "GET", f"/guilds/{gid}/channels", headers)
                for ch in channels or []:
                    try:
                        await _discord_req(
                            session,
                            "PATCH",
                            f"/channels/{ch['id']}",
                            headers,
                            {"name": target_name},
                        )
                        report["renamed_channels"] += 1
                        await asyncio.sleep(0.3)
                    except Exception as exc:
                        report["errors"].append(f"تغيير اسم روم {ch.get('id')}: {exc}")
            except Exception as exc:
                report["errors"].append(f"جلب الرومات لتغيير الأسماء: {exc}")

        if req.rename_roles and req.new_role_name.strip():
            target_role_name = req.new_role_name.strip()
            try:
                roles = await _discord_req(session, "GET", f"/guilds/{gid}/roles", headers)
                for role in roles or []:
                    if role.get("name") == "@everyone" or role.get("managed"):
                        continue
                    try:
                        await _discord_req(
                            session,
                            "PATCH",
                            f"/guilds/{gid}/roles/{role['id']}",
                            headers,
                            {"name": target_role_name},
                        )
                        report["renamed_roles"] += 1
                        await asyncio.sleep(0.3)
                    except Exception as exc:
                        report["errors"].append(f"تغيير اسم رتبة {role.get('id')}: {exc}")
            except Exception as exc:
                report["errors"].append(f"جلب الرتب لتغيير الأسماء: {exc}")

    return {"tool": "NOX NUKER", "guild_id": gid, "report": report}
