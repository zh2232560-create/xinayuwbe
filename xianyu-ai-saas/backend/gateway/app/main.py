"""
API 网关 —— 统一入口
路由转发、鉴权、限流、日志
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx

from common.config import (
    DEBUG,
    PROJECT_NAME,
    USER_SERVICE_PORT,
    SHOP_SERVICE_PORT,
    PRODUCT_SERVICE_PORT,
    MESSAGE_SERVICE_PORT,
    AI_SERVICE_PORT,
    ORDER_SERVICE_PORT,
    BILLING_SERVICE_PORT,
    RISK_SERVICE_PORT,
)


SERVICE_MAP = {
    "/api/v1/user": f"http://127.0.0.1:{USER_SERVICE_PORT}",
    "/api/v1/shop": f"http://127.0.0.1:{SHOP_SERVICE_PORT}",
    "/api/v1/product": f"http://127.0.0.1:{PRODUCT_SERVICE_PORT}",
    "/api/v1/message": f"http://127.0.0.1:{MESSAGE_SERVICE_PORT}",
    "/api/v1/ai": f"http://127.0.0.1:{AI_SERVICE_PORT}",
    "/api/v1/order": f"http://127.0.0.1:{ORDER_SERVICE_PORT}",
    "/api/v1/billing": f"http://127.0.0.1:{BILLING_SERVICE_PORT}",
    "/api/v1/risk": f"http://127.0.0.1:{RISK_SERVICE_PORT}",
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.http_client = httpx.AsyncClient(timeout=30.0)
    yield
    await app.state.http_client.aclose()


app = FastAPI(title=f"{PROJECT_NAME} Gateway", debug=DEBUG, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _match_service(path: str) -> str | None:
    for prefix, target in SERVICE_MAP.items():
        if path.startswith(prefix):
            return target
    return None


@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy(request: Request, path: str):
    target_base = _match_service(f"/{path}")
    if target_base is None:
        return JSONResponse(status_code=404, content={"ok": False, "error": "路由未找到"})

    target_url = f"{target_base}/{path}"
    body = await request.body()
    headers = dict(request.headers)
    headers.pop("host", None)

    try:
        resp = await request.app.state.http_client.request(
            method=request.method,
            url=target_url,
            headers=headers,
            content=body,
            params=request.query_params,
        )
        return JSONResponse(
            status_code=resp.status_code,
            content=resp.json() if resp.text else {"ok": True},
        )
    except Exception as e:
        return JSONResponse(status_code=502, content={"ok": False, "error": str(e)})


if __name__ == "__main__":
    import uvicorn
    from common.config import GATEWAY_PORT

    uvicorn.run("main:app", host="0.0.0.0", port=GATEWAY_PORT, reload=DEBUG)