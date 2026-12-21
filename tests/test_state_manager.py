from typing import List

import pytest
from fastapi import FastAPI
from pydantic_settings import BaseSettings

from fastapi_components.components.base import BaseComponent
from fastapi_components.state import State
from fastapi_components.state_manager import FastAPIStateManager, StateManager


class DummySettings(BaseSettings):
    app_name: str = "demo"


class RecordingComponent(BaseComponent):
    def __init__(self, name: str, events: List[str]) -> None:
        self.name = name
        self.events = events

    async def startup(self, state: State) -> State:
        self.events.append(f"start:{self.name}")
        setattr(state, self.name, f"ready:{state.settings.app_name}")
        return state

    async def shutdown(self) -> None:
        self.events.append(f"stop:{self.name}")


@pytest.mark.asyncio
async def test_state_manager_startup_and_reverse_shutdown() -> None:
    events: List[str] = []
    manager = StateManager(
        components=[
            RecordingComponent("first", events),
            RecordingComponent("second", events),
        ],
        settings=DummySettings(),
    )

    assert not manager.started
    await manager.shutdown()
    assert events == []

    await manager.startup()
    assert manager.started
    assert manager.state.first == "ready:demo"
    assert manager.state.second == "ready:demo"

    await manager.shutdown()
    assert events == ["start:first", "start:second", "stop:second", "stop:first"]


@pytest.mark.asyncio
async def test_fastapi_state_manager_hooks() -> None:
    events: List[str] = []
    manager = FastAPIStateManager(
        components=[RecordingComponent("service", events)],
        settings=DummySettings(app_name="api"),
    )

    app = FastAPI()
    manager.set_startup_hook(app)
    manager.set_shutdown_hook(app)

    async with app.router.lifespan_context(app):
        assert app.state.service == "ready:api"
        assert events == ["start:service"]

    assert events == ["start:service", "stop:service"]
