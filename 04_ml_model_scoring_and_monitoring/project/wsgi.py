"""ASGI entry point, e.g. ``uvicorn wsgi:app`` or
``gunicorn -k uvicorn.workers.UvicornWorker wsgi:app``."""
from app import app


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
