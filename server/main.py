import uvicorn
from src.app import app

PORT = 8000


if __name__ == "__main__":
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=PORT,
    )
