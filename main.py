import os
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError, HTTPException
import uvicorn
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from database import engine, Base
from routes import whatsapp
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import IntegrityError, OperationalError, ProgrammingError, DataError
from exceptions import (
    integrity_error_handler,
    operational_error_handler,
    programming_error_handler,
    data_error_handler,
    http_exception_handler,
    generic_exception_handler,
    validation_exception_handler
)

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield
    engine.dispose()

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],           # list of allowed origins
    allow_credentials=True,        # allow cookies / auth headers
    allow_methods=["*"],           # allow all HTTP methods
    allow_headers=["*"],           # allow all custom headers
)

app.add_exception_handler(IntegrityError, integrity_error_handler)
app.add_exception_handler(OperationalError, operational_error_handler)
app.add_exception_handler(ProgrammingError, programming_error_handler)
app.add_exception_handler(DataError, data_error_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

@app.get("/")
async def root():
    return {'message': 'App running successfully!'}

@app.get("/health")
async def check_health():
    return {'message' : 'Server Reached!'}

app.include_router(whatsapp.router)

def start():
    port = int(os.getenv("PORT", 8080))
    host = os.getenv("HOST", "127.0.0.1")
    uvicorn.run("main:app", host = host, port = port, reload = True)

if __name__ == "__main__":
    start()