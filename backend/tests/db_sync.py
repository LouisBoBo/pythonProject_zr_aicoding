"""测试时将 app.database 与关键模块的 engine/SessionLocal 绑定到同一内存库。"""

from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

import app.database as db_module
import app.main as main_module
import app.permissions as permissions_module
import app.routers.quality as quality_router_module
import app.seed_analytics as seed_analytics_module


@contextmanager
def use_test_database(test_engine, session_factory) -> Iterator[None]:
    patched = [
        (db_module, "engine", test_engine),
        (db_module, "SessionLocal", session_factory),
        (main_module, "engine", test_engine),
        (main_module, "SessionLocal", session_factory),
        (seed_analytics_module, "SessionLocal", session_factory),
        (permissions_module, "SessionLocal", session_factory),
        (quality_router_module, "SessionLocal", session_factory),
    ]
    saved = [(mod, name, getattr(mod, name)) for mod, name, _ in patched]
    try:
        for mod, name, value in patched:
            setattr(mod, name, value)
        yield
    finally:
        for mod, name, old in saved:
            setattr(mod, name, old)