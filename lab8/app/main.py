import logging
import os

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.db import apply_migrations
from app.routers import admin, auth, users

logging.basicConfig(
    level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s'
)
logger = logging.getLogger('lab8')

app = FastAPI(title='Lab 8 — Nginx & Security', version='1.0.0')

# CORS: разрешаем только доверенный источник фронтенда
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv('CORS_ORIGINS', 'http://localhost:8080').split(
        ','
    ),
    allow_methods=['GET', 'POST', 'PUT', 'DELETE'],
    allow_headers=['Authorization', 'Content-Type'],
)


@app.middleware('http')
async def security_headers(request: Request, call_next):
    """Защитные HTTP-заголовки на все ответы."""
    response = await call_next(request)
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['Referrer-Policy'] = 'no-referrer'
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "img-src 'self' data: https://fastapi.tiangolo.com"
    )
    return response


app.include_router(auth.router)
app.include_router(users.router)
app.include_router(admin.router)


@app.on_event('startup')
def startup():
    apply_migrations()
    logger.info('Migrations applied')


def error_response(status_code: int, code: str, message: str, details=None):
    return JSONResponse(
        status_code=status_code,
        content={
            'error': {'code': code, 'message': message, 'details': details}
        },
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return error_response(exc.status_code, 'http_error', str(exc.detail))


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
):
    details = [
        {
            'field': '.'.join(str(p) for p in err['loc'][1:]),
            'message': err['msg'],
        }
        for err in exc.errors()
    ]
    return error_response(
        422, 'validation_error', 'Invalid input data', details
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.error('Unhandled error: %s', exc)
    return error_response(500, 'internal_error', 'Internal server error')
