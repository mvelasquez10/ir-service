from typing import Optional
from bson import ObjectId
from pybreaker import CircuitBreaker
from datetime import datetime, UTC
import pymongo
import gridfs
from ir_entities.session_scheme import ProcessStatus, SessionDocument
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

        self.client = pymongo.MongoClient(
            uri,
            serverSelectionTimeoutMS=server_timeout_ms
        )
        self.db = self.client[db_name]
        self.collection = self.db[collection_name]
        self.circuit_breaker: CircuitBreaker = circuit_breaker_factory.get_instance(
            __name__)

    def update_session(self, id: str, old_status: ProcessStatus, new_status: ProcessStatus, agent_id: str) -> str:
        with self.circuit_breaker.calling():
            update_fields = {"status": f"{new_status.value}",
                             "agent_id": f"{agent_id}"}
            if new_status == ProcessStatus.PROCESSING:
                update_fields["sent"] = datetime.now(UTC)

            result = self.collection.find_one_and_update({"_id": ObjectId(id), "status": old_status.value}, {
                                                         "$set": update_fields})
            return str(result['_id']) if result else ""

    def get_session(self, id: str) -> Optional[SessionDocument]:
        with self.circuit_breaker.calling():
            result = self.collection.find_one({"_id": ObjectId(id)})
            return SessionDocument.from_dict(result) if result else None

    def get_image_gridfs(self, file_id: str) -> Optional[bytes]:
        with self.circuit_breaker.calling():
            fs = gridfs.GridFS(self.db)
            file_data = fs.get(ObjectId(file_id))
            return file_data.read() if file_data else None
