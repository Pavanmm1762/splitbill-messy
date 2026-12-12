"""Domain errors and HTTP error mapping."""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


class MissingGroup(Exception):
    pass


class InvalidExpense(Exception):
    pass


def register_handlers(application: FastAPI) -> None:
    @application.exception_handler(MissingGroup)
    async def missing_group(request: Request, error: MissingGroup):
        return JSONResponse(status_code=404, content={"detail": str(error)})

    @application.exception_handler(InvalidExpense)
    async def invalid_expense(request: Request, error: InvalidExpense):
        return JSONResponse(status_code=400, content={"detail": str(error)})

    @application.exception_handler(Exception)
    async def unexpected_error(request: Request, error: Exception):
        logger.error(
            "Unhandled request error: %s %s", request.method, request.url.path, exc_info=error
        )
        return JSONResponse(status_code=500, content={"detail": "internal server error"})
