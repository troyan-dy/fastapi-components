from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from pydantic_settings import BaseSettings

from fastapi_components.components.http_session import AIOHTTPSessionComponent
from fastapi_components.components.kafka_producer import KafkaProducerComponent
from fastapi_components.components.mongo import MotorComponent
from fastapi_components.components.postgres import AIOPostgresComponent
from fastapi_components.components.redis import AIORedisComponent
from fastapi_components.state import State


class AllSettings(BaseSettings):
    redis_dsn: str = "redis://localhost:6379/0"
    postgres_dsn: str = "postgresql://user:pass@localhost:5432/db"
    mongo_dsn: str = "mongodb://localhost:27017"
    kafka_servers: list[str] = ["localhost:9092"]


@pytest.mark.asyncio
async def test_aiohttp_session_component_lifecycle() -> None:
    component = AIOHTTPSessionComponent()
    assert component.session is None
    await component.shutdown()

    state = State({"settings": AllSettings()})
    state = await component.startup(state)
    assert component.session is not None
    assert state.session is component.session
    assert not component.session.closed

    await component.shutdown()
    assert component.session.closed


@pytest.mark.asyncio
async def test_redis_component_lifecycle() -> None:
    component = AIORedisComponent()
    assert component.redis is None
    await component.shutdown()

    fake_pool = MagicMock()
    fake_pool.wait_closed = AsyncMock()
    state = State({"settings": AllSettings()})

    with patch(
        "fastapi_components.components.redis.aioredis.create_redis_pool",
        new=AsyncMock(return_value=fake_pool),
    ) as create_pool:
        state = await component.startup(state)

    create_pool.assert_awaited_once_with("redis://localhost:6379/0")
    assert state.redis is fake_pool

    await component.shutdown()
    fake_pool.close.assert_called_once()
    fake_pool.wait_closed.assert_awaited_once()


@pytest.mark.asyncio
async def test_postgres_component_lifecycle() -> None:
    component = AIOPostgresComponent()
    assert component.engine is None
    await component.shutdown()

    fake_engine = MagicMock()
    fake_engine.wait_closed = AsyncMock()
    state = State({"settings": AllSettings()})

    with patch(
        "fastapi_components.components.postgres.create_engine",
        new=AsyncMock(return_value=fake_engine),
    ) as mock_create_engine:
        state = await component.startup(state)

    mock_create_engine.assert_awaited_once_with("postgresql://user:pass@localhost:5432/db")
    assert state.db is fake_engine

    await component.shutdown()
    fake_engine.close.assert_called_once()
    fake_engine.wait_closed.assert_awaited_once()


@pytest.mark.asyncio
async def test_mongo_component_lifecycle() -> None:
    component = MotorComponent()
    assert component.mongo is None
    await component.shutdown()

    fake_client = MagicMock()
    state = State({"settings": AllSettings()})

    with patch(
        "fastapi_components.components.mongo.AsyncIOMotorClient",
        return_value=fake_client,
    ) as mock_client:
        state = await component.startup(state)

    mock_client.assert_called_once_with("mongodb://localhost:27017")
    assert state.mongo is fake_client

    await component.shutdown()
    fake_client.close.assert_called_once()


@pytest.mark.asyncio
async def test_kafka_producer_component_lifecycle() -> None:
    component = KafkaProducerComponent()
    assert component.producer is None
    await component.shutdown()

    fake_producer = MagicMock()
    fake_producer.start = AsyncMock()
    fake_producer.stop = AsyncMock()
    state = State({"settings": AllSettings()})

    with patch(
        "fastapi_components.components.kafka_producer.aiokafka.AIOKafkaProducer",
        return_value=fake_producer,
    ) as mock_producer:
        state = await component.startup(state)

    mock_producer.assert_called_once_with(bootstrap_servers=["localhost:9092"])
    fake_producer.start.assert_awaited_once()
    assert state.producer is fake_producer

    await component.shutdown()
    fake_producer.stop.assert_awaited_once()
