import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.domain_exception_handlers import register_domain_exception_handlers
from src.routers import (
    auth_router,
    category_router,
    need_router,
    pledge_router,
    shelter_router,
    user_router,
)
from src.scheduler import start_scheduler, stop_scheduler

logging.basicConfig(level=logging.INFO)

@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(title="SafeHaven API", lifespan=lifespan)

register_domain_exception_handlers(app)

origins = [
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(user_router.router)
app.include_router(shelter_router.router)
app.include_router(need_router.router)
app.include_router(category_router.router)
app.include_router(pledge_router.router)


# ------------------------------
# Health Check
# ------------------------------
@app.get("/")
async def root():
    return {"message": "SafeHaven API is running!"}
