# fastapi-components

Composable async dependency and lifecycle components for FastAPI services.

`fastapi-components` provides a lightweight `StateManager` / `FastAPIStateManager` and a collection of pluggable async components (HTTP session, Redis, PostgreSQL, MongoDB, Kafka) that initialize sequentially on application startup, attach their clients to `app.state`, and shut down cleanly in reverse order.

## Installation

Install the core package:

```bash
pip install fastapi-components
```

Install with optional extras for the components you need:

```bash
pip install "fastapi-components[web,aiohttp,redis]"
# Available extras: web, aiohttp, redis, postgres, mongo, kafka, all
```

Requires Python 3.11+.

## Quickstart

```python
from fastapi import APIRouter, FastAPI, Request
from pydantic import RedisDsn
from pydantic_settings import BaseSettings

from fastapi_components.components.http_session import AIOHTTPSessionComponent
from fastapi_components.components.redis import AIORedisComponent
from fastapi_components.state_manager import FastAPIStateManager

router = APIRouter()


@router.get("/redis_set")
async def redis_set(key: str, value: str, request: Request) -> str:
    await request.app.state.redis.set(key, value)
    return "OK"


@router.post("/send_http")
async def send_http(request: Request) -> str:
    async with request.app.state.session.get("https://wikipedia.org") as response:
        return await response.text()


class Settings(BaseSettings):
    redis_dsn: RedisDsn


def create_app() -> FastAPI:
    settings = Settings()
    state_manager = FastAPIStateManager(
        components=[
            AIORedisComponent(),
            AIOHTTPSessionComponent(),
        ],
        settings=settings,
    )

    app = FastAPI()
    app.include_router(router)
    state_manager.set_startup_hook(app)
    state_manager.set_shutdown_hook(app)
    return app
```

See [examples/simple.py](examples/simple.py) for the complete example.

## Built-in Components

| Component | Extra | Required `settings` field | Attached `state` attribute |
| --- | --- | --- | --- |
| `AIOHTTPSessionComponent` | `aiohttp` | — | `state.session` (`aiohttp.ClientSession`) |
| `AIORedisComponent` | `redis` | `redis_dsn` | `state.redis` (`aioredis.ConnectionsPool`) |
| `AIOPostgresComponent` | `postgres` | `postgres_dsn` | `state.db` (`aiopg.sa.Engine`) |
| `MotorComponent` | `mongo` | `mongo_dsn` | `state.mongo` (`AsyncIOMotorClient`) |
| `KafkaProducerComponent` | `kafka` | `kafka_servers` (`list[str]`) | `state.producer` (`AIOKafkaProducer`) |

## Custom Components

Subclass `BaseComponent` to manage your own async resources:

```python
from fastapi_components.components.base import BaseComponent
from fastapi_components.state import State


class CustomComponent(BaseComponent):
    async def startup(self, state: State) -> State:
        state.custom = "initialized"
        return state

    async def shutdown(self) -> None:
        pass
```

Components start sequentially in the order provided to `StateManager`, so later components can read attributes placed on `state` by earlier ones, and shut down in reverse order.

## Logging Utilities

`fastapi_components.logging` includes helpers to route standard `logging` records through [Loguru](https://github.com/Delgan/loguru):

```python
from fastapi_components.logging import LoggerMixin, LoggerSettings, setup_logging

setup_logging(LoggerSettings(json_enabled=True, level="INFO"))
```

## Development

```bash
poetry install -E all
make format
make lint
make test
```

## Links

- PyPI: https://pypi.org/project/fastapi-components/
- License: [MIT](LICENSE)
