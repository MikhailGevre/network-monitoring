from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exception.device_exception import (DeviceNotFoundError,DeviceAlreadyExistsError)


def register_exception_handlers(app: FastAPI):

    @app.exception_handler(DeviceNotFoundError)
    async def device_not_found_handler(request: Request,exc: DeviceNotFoundError):
        return JSONResponse(
            status_code=404,
            content={"detail": str(exc)}
        )

    @app.exception_handler(DeviceAlreadyExistsError)
    async def device_exists_handler(request: Request,exc: DeviceAlreadyExistsError):
        return JSONResponse(
            status_code=409,
            content={"detail": str(exc)}
        )

    @app.exception_handler(Exception)
    async def exception_handler(request: Request,exc: Exception):
        return JSONResponse(
            status_code=500,
            content={"detail": str("Internal Server Error")}
        )