import time
from pika import ConnectionParameters, BlockingConnection, PlainCredentials, BasicProperties, exceptions
from pika.adapters.blocking_connection import BlockingChannel
from pybreaker import CircuitBreaker
from quart import Quart
from broker.image_producer import Producer
from utils.circuit_breaker_factory import CircuitBreakerFactory
from typing import Optional


class ProducerRabbitmq(Producer):
    def __init__(
            self,
            app: Quart,
            host: str,
            port: str,
            circuit_breaker_factory: CircuitBreakerFactory,
            queue: str = 'image_waiting_event',
            error_queue: str = 'error_queue',
            credentials:  PlainCredentials = PlainCredentials(
                'guest', 'guest'),
            server_timeout_s: int = 10
    ) -> None:
        self.app: Quart = app
        self.circuit_breaker: CircuitBreaker = circuit_breaker_factory.get_instance(
            __name__)
        self.conection_parameters = ConnectionParameters(
            host=host,
            port=port,
            credentials=credentials,
            socket_timeout=server_timeout_s,
            heartbeat=60
        )
        self.queue: str = queue
        self.error_queue: str = error_queue
        self.connection: Optional[BlockingConnection] = None
        self.try_server_connection()

    async def send_image_event(self, id) -> None:
        try:
            with self.circuit_breaker.calling():
                if not self.is_connection_open():
                    self.try_server_connection()

                if self.channel and self.channel.is_open:
                    self.channel.basic_publish(
                        exchange='',
                        routing_key=self.queue,
                        body=id,
                        properties=BasicProperties(
                            delivery_mode=2,
                            headers={'x-deduplication-header': id}
                        )
                    )
                else:
                    self.app.logger.error("Channel is not open.")
        except exceptions.AMQPConnectionError as e:
            self.app.logger.error(f'AMQP Connection Error: {e}')
            self.close_channel()
        except Exception as e:
            self.app.logger.error(f'Unexpected error: {e}')
            self.close_channel()

    def is_connection_open(self) -> bool:
        if self.connection is None:
            return False
        try:
            self.connection.process_data_events()
            return self.connection.is_open
        except Exception as e:
            self.app.logger.error(f'Error checking connection status: {e}')
            return False

    def try_server_connection(self) -> None:
        while True:
            try:
                self.app.logger.info('IR-SERVICE: Trying to connect to RabbitMQ')
                self.connection = BlockingConnection(self.conection_parameters)
                self.channel: BlockingChannel = self.connection.channel()
                self.channel.queue_declare(queue=self.queue, durable=True, arguments={'x-message-deduplication': True})
                self.channel.queue_declare(queue=self.error_queue, durable=True, arguments={'x-message-deduplication': True})
                self.app.logger.info('IR-SERVICE: Connected')
                break
            except exceptions.AMQPConnectionError as e:
                self.app.logger.warn(f'Connection to RabbitMQ service failed: {e}')
                time.sleep(5)
            except Exception as e:
                self.app.logger.error(f'Unexpected error: {e}')
                time.sleep(5)

    def close_channel(self) -> None:
        if hasattr(self, 'channel') and self.channel and self.channel.is_closed:
            self.channel.close()
 
        if self.connection and not self.connection.is_closed:
            self.connection.close()
