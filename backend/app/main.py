"""FastAPI entrypoint. Mounts every router under /api so the frontend can
call /api/scan, /api/generate-mcp, etc."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routes import connection, deploy, generate, scan, test_tools, tools

app = FastAPI(
    title="MCPBuilderAI",
    version="0.1.0",
    docs_url="/docs",
    redoc_url=None,
)

_origins = [o.strip() for o in settings.FRONTEND_ORIGIN.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["meta"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(scan.router, prefix="/api")
app.include_router(tools.router, prefix="/api")
app.include_router(connection.router, prefix="/api")
app.include_router(test_tools.router, prefix="/api")
app.include_router(generate.router, prefix="/api")
app.include_router(deploy.router, prefix="/api")
