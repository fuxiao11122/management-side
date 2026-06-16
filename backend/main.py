from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, Response, StreamingResponse
from routers.avatar_router import router as avatar_router
from routers.image_router import router as image_router
from routers.tts_router import router as tts_router
from routers.did_router import router as did_router
from routers.auth_router import router as auth_router
from routers.admin_chat_router import router as admin_chat_router
from routers.tourism_router    import router as tourism_router
from routers.knowledge_router      import router as knowledge_router
from routers.digital_human_router  import router as digital_human_router
from routers.scenic_router         import router as scenic_router
import httpx
import os

app = FastAPI(
    title="景区数字人导览系统",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(avatar_router)
app.include_router(image_router)
app.include_router(tts_router)
app.include_router(did_router)
app.include_router(auth_router)
app.include_router(admin_chat_router)
app.include_router(tourism_router)
app.include_router(knowledge_router)
app.include_router(digital_human_router)
app.include_router(scenic_router)


@app.get("/health")
def health():
    return {"status": "ok"}


# /cloud/* → 透明代理到 RAG 服务（替代 vite dev 的 proxy 配置）
_RAG_BASE = "https://u891802-x4xd-7f8146e7.bjb2.seetacloud.com:8443/rag"
_PROXY_SKIP_HEADERS = {"host", "connection", "transfer-encoding", "content-length"}

@app.api_route("/cloud/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def cloud_proxy(path: str, request: Request):
    target = f"{_RAG_BASE}/{path}"
    if request.url.query:
        target += f"?{request.url.query}"

    body = await request.body()
    fwd_headers = {
        k: v for k, v in request.headers.items()
        if k.lower() not in _PROXY_SKIP_HEADERS
    }

    # SSE 流式响应（/cloud/chat 等）
    if request.headers.get("accept") == "text/event-stream" or "stream" in path:
        async def _stream():
            async with httpx.AsyncClient(verify=False, timeout=None) as client:
                async with client.stream(
                    request.method, target, content=body, headers=fwd_headers
                ) as r:
                    async for chunk in r.aiter_bytes():
                        yield chunk

        return StreamingResponse(
            _stream(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    # 普通请求
    async with httpx.AsyncClient(verify=False, timeout=30) as client:
        r = await client.request(
            request.method, target, content=body, headers=fwd_headers
        )
    return Response(
        content=r.content,
        status_code=r.status_code,
        media_type=r.headers.get("content-type", "application/json"),
    )


# ── 前端静态文件（生产模式）────────────────────────────────
_dist = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
if os.path.isdir(_dist):
    app.mount("/assets", StaticFiles(directory=os.path.join(_dist, "assets")), name="assets")
    _live2d = os.path.join(_dist, "live2d")
    if os.path.isdir(_live2d):
        app.mount("/live2d", StaticFiles(directory=_live2d), name="live2d")

_static = os.path.join(os.path.dirname(__file__), "static")
if os.path.isdir(_static):
    app.mount("/static", StaticFiles(directory=_static), name="static_files")

if os.path.isdir(_dist):
    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        # /admin/* → 管理端 SPA
        if full_path.startswith("admin"):
            admin_html = os.path.join(_dist, "admin", "index.html")
            if os.path.isfile(admin_html):
                return FileResponse(admin_html)
        # 直接文件（favicon 等）
        candidate = os.path.join(_dist, full_path)
        if os.path.isfile(candidate):
            return FileResponse(candidate)
        # 兜底 → 游客端 SPA
        return FileResponse(os.path.join(_dist, "index.html"))
