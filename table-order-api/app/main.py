from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.exceptions import AppException
from app.routers import auth, menu, order, table, call, sse

app = FastAPI(title="Table Order API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

import os
os.makedirs(settings.upload_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")

app.include_router(auth.router)
app.include_router(menu.router)
app.include_router(order.router)
app.include_router(table.router)
app.include_router(call.router)
app.include_router(sse.router)


@app.on_event("startup")
async def startup():
    from app.database import init_db, engine
    from app.models import Base
    init_db()
    from app.database import engine as db_engine
    async with db_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(status_code=exc.status_code, content={
        "error_code": exc.error_code,
        "message": exc.message,
        "detail": exc.error_detail or {},
    })


@app.get("/health")
async def health():
    return {"status": "ok"}
