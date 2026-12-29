import os
import sys

from alembic.config import Config

from alembic import command

if __name__ == "__main__":
    if os.environ.get("DATABASE_URL"):
        command.upgrade(Config("alembic.ini"), "head")

    os.execvp(
        sys.executable,
        [
            sys.executable,
            "-m",
            "uvicorn",
            "main:app",
            "--host",
            "0.0.0.0",
            "--port",
            "8000",
            "--reload",
        ],
    )