"""Pytest config — ensures the src layout is importable."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "src"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Ensure offline defaults so tests never reach external services unless
# explicitly enabled.
os.environ.setdefault("OPENAI_API_KEY", "")
os.environ.setdefault("GOOGLE_API_KEY", "")
os.environ.setdefault("GOOGLE_CSE_ID", "")
os.environ.setdefault("NEXUS_ENV", "test")
os.environ.setdefault(
    "DATABASE_URL", "postgresql+asyncpg://nexus:nexus_dev_password@localhost:5432/nexus_test"
)
