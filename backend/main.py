from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.workflows import router as workflows_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan events."""
    from db.database import create_tables
    create_tables()
    print("FlowForge backend starting...")
    yield


app = FastAPI(title="FlowForge", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(workflows_router)


@app.get("/api/health")
async def health_check():
    """Return service health status."""
    return {"status": "ok"}
