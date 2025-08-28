from broker.image_producer import Producer
from broker.image_producer_rabbitmq import ProducerRabbitmq

from pika import PlainCredentials
from quart import Quart

from utils.circuit_breaker_factory import CircuitBreakerFactory


class ProducerFactory:
    def __init__(self, app: Quart, circuit_braker_factory: CircuitBreakerFactory) -> None:
        self.app: Quart = app
        self.circuit_braker_factory: CircuitBreakerFactory = circuit_braker_factory

    def get_instance(self) -> Producer:
        return ProducerRabbitmq(
            app=self.app,
            host=str(self.app.config.get('RABBIT_HOST')),
            port=str(self.app.config.get('RABBIT_PORT')),
            credentials=PlainCredentials(str(self.app.config.get(
                'RABBIT_USER')), str(self.app.config.get('RABBIT_PASS'))),
            queue=str(self.app.config.get('RABBIT_QUEUE')),
            circuit_breaker_factory=self.circuit_braker_factory,
            server_timeout_s=int(str(self.app.config.get('RABBIT_SERVER_TIMEOUT_S')) if self.app.config.get(
                'RABBIT_SERVER_TIMEOUT_S') else 10)
        )
