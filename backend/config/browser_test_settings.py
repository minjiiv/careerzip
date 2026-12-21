"""File-backed temporary SQLite database for concurrent browser requests only."""
import tempfile
from pathlib import Path

from .settings import *  # noqa: F403

DATA_GO_KR_API_KEY = ""

# LiveServer's shared in-memory SQLite connection cannot safely serve simultaneous
# Vue requests. Isolate connections with a temporary file, never the developer DB.
_browser_database = tempfile.TemporaryDirectory(prefix="careerzip-browser-")
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": Path(_browser_database.name) / "unused.sqlite3",
        "TEST": {"NAME": Path(_browser_database.name) / "test.sqlite3"},
    }
}
