from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exception.device_exception import DeviceNotFoundError, DeviceAlreadyExistsError, InvalidIpAddressError, \
    DeviceBatchValidationError
from app.exception.terminal_exception import TerminalNotFoundError, TerminalAlreadyExistsError, \
    TerminalBatchValidationError
from app.exception.user_exception import UserNotFoundError, UserAlreadyExistsError


def register_exception_handlers(app: FastAPI):
    @app.exception_handler(DeviceNotFoundError)
    async def device_not_found_handler(request: Request, exc: DeviceNotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(DeviceAlreadyExistsError)
    async def device_exists_handler(request: Request, exc: DeviceAlreadyExistsError):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(DeviceBatchValidationError)
    async def device_batch_validation_handler(request: Request, exc: DeviceBatchValidationError):
        return JSONResponse(status_code=400, content={"detail": str(exc)})

    @app.exception_handler(InvalidIpAddressError)
    async def invalid_ip_handler(request: Request, exc: InvalidIpAddressError):
        return JSONResponse(status_code=400, content={"detail": str(exc)})

    @app.exception_handler(UserNotFoundError)
    async def user_not_found_handler(request: Request, exc: UserNotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(UserAlreadyExistsError)
    async def user_already_exists_handler(request: Request, exc: UserAlreadyExistsError):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(TerminalNotFoundError)
    async def terminal_not_found_handler(request: Request, exc: TerminalNotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(TerminalAlreadyExistsError)
    async def terminal_already_exists_handler(request: Request, exc: TerminalAlreadyExistsError):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(TerminalBatchValidationError)
    async def device_batch_validation_handler(request: Request, exc: TerminalBatchValidationError):
        return JSONResponse(status_code=400, content={"detail": str(exc)})

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        return JSONResponse(status_code=500, content={"detail": "Internal Server Error"})