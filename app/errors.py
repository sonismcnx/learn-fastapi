from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class BookstoreException(Exception):
    """Base custom exception for our API."""

    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail


def register_exception_handlers(app: FastAPI):
    """Attach global error handlers to the app."""

    @app.exception_handler(BookstoreException)
    async def bookstore_exception_handler(request: Request, exc: BookstoreException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": True,
                "detail": exc.detail,
                "status_code": exc.status_code,
            },
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        """Catch any unexpected crash — never expose raw tracebacks to users."""
        return JSONResponse(
            status_code=500,
            content={
                "error": True,
                "detail": "An unexpected error occurred. Please try again.",
                "status_code": 500,
            },
        )
