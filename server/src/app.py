from fastapi import FastAPI
from src.routers import auth_router, user_router, shelter_router

app = FastAPI(title="SafeHaven API")

app.include_router(auth_router.router)
app.include_router(user_router.router)
app.include_router(shelter_router.router)


# ------------------------------
# Health Check
# ------------------------------
@app.get("/")
async def root():
    return {"message": "SafeHaven API is running!"}
