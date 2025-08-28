import gridfs
import logging
from typing import Optional
from bson import ObjectId
import motor.motor_asyncio
from datetime import datetime, UTC
from pybreaker import CircuitBreaker
from pymongo.results import InsertOneResult, UpdateResult
from ir_entities.session_scheme import ImageDocument, ProcessStatus, SceneDocument, SessionDocument
from repository.image_repository import Repository
from utils.circuit_breaker_factory import CircuitBreakerFactory


class RepositoryMongo(Repository):
    def __init__(
        self,
        host,
        port,
        db_name,
        collection_name,
        circuit_breaker_factory: CircuitBreakerFactory,
        user=None,
        password=None,
        protocol='mongodb',
        server_timeout_ms=10000
    ) -> None:
        uri = f'{host}:{port}'

        if user and password:
            uri = f"{protocol}://{user}:{password}@{uri}"
        else:
            uri = f"{protocol}://{uri}"

        self.client = motor.motor_asyncio.AsyncIOMotorClient(
            uri,
            serverSelectionTimeoutMS=server_timeout_ms
        )
        self.db = self.client[db_name]
        self.collection = self.db[collection_name]
        self.circuit_breaker: CircuitBreaker = circuit_breaker_factory.get_instance(
            __name__)

    async def upload_image_gridfs(self, image_data: bytes) -> Optional[ObjectId]:
        fs = motor.motor_asyncio.AsyncIOMotorGridFSBucket(self.db)

        try:
            async with fs.open_upload_stream(
                filename='',
                chunk_size_bytes=(255 * 1024)
            ) as upload_stream:
                await upload_stream.write(image_data)

        except Exception as e:
            logging.error(f'Error uploading image to GridFS: {e}')
            return None

        return upload_stream._id

    async def create_image(self, session_id: str, scene_id: str, image: ImageDocument) -> str:
        image_dict = image.to_dict()
        image_dict['_id'] = ObjectId()
        with self.circuit_breaker.calling():
            gridfs_file_id = await self.upload_image_gridfs(image.image)
            if not gridfs_file_id:
                return ""

            image_dict['gridfs_file_id'] = gridfs_file_id
            result: UpdateResult = await self.collection.update_one(
                {
                    "_id": ObjectId(session_id),
                    "scenes._id": ObjectId(scene_id)
                },
                {
                    "$push":
                    {
                        "scenes.$.images":
                        image_dict
                    }
                })
            return str(image_dict['_id']) if result.modified_count > 0 else ""

    async def create_scene(self, session_id: str, scene: SceneDocument) -> str:
        scene_dict = scene.to_dict()
        scene_dict['_id'] = ObjectId()
        with self.circuit_breaker.calling():
            result: UpdateResult = await self.collection.update_one(
                {
                    "_id": ObjectId(session_id)
                },
                {
                    "$push":
                    {
                        "scenes":
                        scene_dict
                    }
                })
            return str(scene_dict['_id']) if result.modified_count > 0 else ""

    async def create_session(self, session: SessionDocument) -> str:
        session_dict = session.to_dict()
        session_dict['_id'] = ObjectId()
        with self.circuit_breaker.calling():
            result: InsertOneResult = await self.collection.insert_one(session_dict)
            return str(result.inserted_id)

    async def update_session_status(self, id: str, old_status: ProcessStatus, new_status: ProcessStatus) -> str:
        with self.circuit_breaker.calling():
            update_fields = {"status": f"{new_status.value}"}
            if new_status == ProcessStatus.COMPLETED:
                update_fields["completed"] = datetime.now(UTC)

            result = await self.collection.find_one_and_update({"_id": ObjectId(id), "status": old_status.value}, {"$set": update_fields})
            return str(result['_id']) if result else ""

    async def get_one_session_by_status(self, status: ProcessStatus) -> str:
        with self.circuit_breaker.calling():
            doc = await self.collection.find_one({"status": f"{status.value}"})
            return str(doc['_id']) if doc else ""

    async def get_session(self, id: str) -> Optional[SessionDocument]:
        with self.circuit_breaker.calling():
            result = await self.collection.find_one({"_id": ObjectId(id)})
            return SessionDocument.from_dict(result) if result else None

    async def save_results(self, session_id: str, results: dict) -> str:
        with self.circuit_breaker.calling():
            result = await self.collection.find_one_and_update({"custom_id": session_id, "status": ProcessStatus.PROCESSING.value}, {"$set": {"results": results}})
            return str(result['_id']) if result else ""

    async def save_filtered_results(self, session_id: str, filtered_results: dict) -> str:
        with self.circuit_breaker.calling():
            result = await self.collection.find_one_and_update({"_id": ObjectId(session_id), "status": ProcessStatus.COMPLETED.value}, {"$set": {"filtered_results": filtered_results}})
            return str(result['_id']) if result else ""

    async def save_answers(self, session_id: str, answers: dict) -> str:
        with self.circuit_breaker.calling():
            result = await self.collection.find_one_and_update({"_id": ObjectId(session_id), "status": ProcessStatus.COMPLETED.value}, {"$set": {"answers": answers}})
            return str(result['_id']) if result else ""
