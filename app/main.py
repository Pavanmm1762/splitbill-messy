from contextlib import asynccontextmanager
from pathlib import Path
import sys

# Make the app package importable when this file is executed directly.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi import FastAPI
import uvicorn

from app.db import initialize_database
from app.exceptions import register_handlers
from app.routes_expenses import router as expenses_router
from app.routes_groups import router as groups_router


@asynccontextmanager
async def lifespan(application: FastAPI):
    initialize_database()
    yield


def create_app() -> FastAPI:
    application = FastAPI(title="SplitBill", lifespan=lifespan)
    register_handlers(application)
    application.include_router(groups_router)
    application.include_router(expenses_router)
    return application


def run() -> None:
    uvicorn.run(create_app(), host="127.0.0.1", port=8000)


if __name__ == "__main__":
    run()
