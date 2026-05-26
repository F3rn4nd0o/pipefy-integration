import logging

from fastapi.encoders import jsonable_encoder
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.routes.clientes import router as clientes_router
from app.api.routes.webhooks import router as webhooks_router
from app.core.errors import AppError
from app.core.logging import configure_logging

configure_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="PefyTeste API", version="1.0.0")


@app.exception_handler(AppError)
def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.code,
            "message": exc.message,
            "details": exc.details,
        },
    )


@app.exception_handler(RequestValidationError)
def validation_error_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "code": "invalid_payload",
            "message": "Payload inválido.",
            # Alguns erros carregam objetos nao serializaveis em ctx (ex.: ValueError).
            "details": {"errors": jsonable_encoder(exc.errors())},
        },
    )


@app.exception_handler(Exception)
def unhandled_error_handler(_: Request, exc: Exception) -> JSONResponse:
    logger.exception("Erro inesperado na aplicação.", exc_info=exc)
    return JSONResponse(
        status_code=500,
        content={
            "code": "internal_server_error",
            "message": "Erro interno do servidor.",
            "details": {},
        },
    )


app.include_router(clientes_router)
app.include_router(webhooks_router)
