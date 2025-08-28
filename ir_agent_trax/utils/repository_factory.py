from quart import Quart

from repository.image_repository import Repository
from repository.image_repository_mongo import RepositoryMongo
from utils.circuit_breaker_factory import CircuitBreakerFactory


class RepositoryFactory:
    def __init__(self, app: Quart, circuit_braker_factory: CircuitBreakerFactory) -> None:
        self.app: Quart = app
        self.circuit_braker_factory: CircuitBreakerFactory = circuit_braker_factory

    def get_instance(self) -> Repository:
        return RepositoryMongo(
            host=self.app.config.get('MONGO_HOST'),
            port=self.app.config.get('MONGO_PORT'),
            db_name=self.app.config.get('MONGO_DB'),
            collection_name=self.app.config.get('MONGO_COLLECTION'),
            user=self.app.config.get('MONGO_USER'),
            password=self.app.config.get('MONGO_PASS'),
            protocol=str(self.app.config.get('MONGO_PROTOCOL')),
            circuit_breaker_factory=self.circuit_braker_factory,
            server_timeout_ms=int(str(self.app.config.get('MONGO_SERVER_TIMEOUT_MS')) if self.app.config.get(
                'MONGO_SERVER_TIMEOUT_MS') else 10000)
        )
