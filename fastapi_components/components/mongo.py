from typing import Annotated, Any, Dict, Optional, TypeAlias

from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import AnyUrl, UrlConstraints

from fastapi_components.components.base import BaseComponent
from fastapi_components.state import State

MongoDsn = Annotated[AnyUrl, UrlConstraints(allowed_schemes=["mongodb"])]

_MongoClient: TypeAlias = AsyncIOMotorClient[Dict[str, Any]]


class MotorComponent(BaseComponent):
    required_settings = {"mongo_dsn": (MongoDsn, ...)}

    mongo: Optional[_MongoClient] = None

    async def startup(self, state: State) -> State:
        self.mongo = AsyncIOMotorClient(str(state.settings.mongo_dsn))  # noqa: WPS601 public API, see class attribute
        state.mongo = self.mongo
        return state

    async def shutdown(self) -> None:
        if self.mongo:
            self.mongo.close()
