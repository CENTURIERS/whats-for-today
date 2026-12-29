import os
import sys

from alembic import command
from alembic.config import Config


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