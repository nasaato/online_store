"""Все ошибки отдаются в одном формате: {"error": "..."}."""
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException


def setup_errors(app: FastAPI):
    @app.exception_handler(HTTPException)
    def http_error(request, exc):
        return JSONResponse({"error": exc.detail}, status_code=exc.status_code)

    @app.exception_handler(RequestValidationError)
    def validation_error(request, exc):
        first = exc.errors()[0]
        field = first["loc"][-1]
        return JSONResponse({"error": f"Неверное поле: {field}"}, status_code=400)
