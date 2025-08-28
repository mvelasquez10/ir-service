import time
from pika import ConnectionParameters, BlockingConnection, PlainCredentials, exceptions, BasicProperties
from pika.adapters.blocking_connection import BlockingChannel
from pybreaker import CircuitBreaker
from quart import Quart, current_app
from handler.tc_handler import init_tc_handler, send_document_tc
from handler.repo_handler import get_session, update_session
from utils.circuit_breaker_factory import CircuitBreakerFactory
from broker.image_consumer import Consumer
from ir_entities.session_scheme import ProcessStatus

app: Quart = current_app


class ConsumerRabbitmq(Consumer):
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
            server_timeout_s: int = 10,
            max_retry: int = 5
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
        self.queue = queue
        self.error_queue = error_queue
        self.max_retry = max_retry

    def start_consuming(self) -> None:
        init_tc_handler()
        self.channel.start_consuming()

    def callback(self, id: str, properties) -> bool:
        document = get_session(id)
        if not document:
            app.logger.error(f'Error processing id: {id}. Document not found!')
            return False

        if not send_document_tc(document):
            raise Exception("Error sending request to tc service")

        properties.headers['x-retry-count'] = 0
        update_session(id, ProcessStatus.WAITING, ProcessStatus.PROCESSING)
        return True

    def _callback(self, channel, method, properties, body):
        id: str = ""
        retry_count = properties.headers.get('x-retry-count', 0)

        try:
            id = body.decode("utf-8")
            app.logger.info(f'Processing id: {id}')
            success = self.callback(id, properties)

            if success:
                channel.basic_ack(delivery_tag=method.delivery_tag)
                app.logger.info(f'Processed id: {id}')
            else:
                channel.basic_nack(
                    delivery_tag=method.delivery_tag, requeue=False)
                app.logger.error(f'Failed to process id: {id}, not requeuing.')
        except Exception as e:
            app.logger.error(f'Error processing message. With the error: {e}')
            retry_count += 1

            if retry_count > self.max_retry:
                channel.basic_publish(
                    exchange='',
                    routing_key=self.error_queue,
                    body=id,
                    properties=BasicProperties(
                        delivery_mode=2,
                        headers={
                            'x-deduplication-header': id,
                            'x-retry-count': retry_count
                        }
                    )
                )
                channel.basic_ack(delivery_tag=method.delivery_tag)
                app.logger.info(f'Sent message to error queue: {id}')
            else:
                channel.basic_publish(
                    exchange='',
                    routing_key=self.queue,
                    body=id,
                    properties=BasicProperties(
                        headers={'x-retry-count': retry_count}
                    )
                )
                channel.basic_ack(delivery_tag=method.delivery_tag)
                app.logger.info(f'Retrying message: {
                                id} (Attempt {retry_count})')

    def try_server_connection(self):
        try:
            app.logger.info(f'IR-AGENT-TC: Trying to connect to RabbitMQ: {self.conection_parameters.host}')
            self.connection = BlockingConnection(self.conection_parameters)
            self.channel: BlockingChannel = self.connection.channel()
            self.channel.queue_declare(queue=self.queue, durable=True, arguments={
                                       'x-message-deduplication': True})
            self.channel.queue_declare(queue=self.error_queue, durable=True, arguments={
                                       'x-message-deduplication': True})
            self.channel.basic_qos(prefetch_count=1)
            self.channel.basic_consume(
                queue=self.queue, on_message_callback=self._callback, auto_ack=False)
            app.logger.info('IR-AGENT-TC: Connected')
        except exceptions.AMQPConnectionError as e:
            self.app.logger.warn(f'Connection to RabbitMQ service failed: {e}')
            time.sleep(5)
        except Exception as e:
            self.app.logger.error(f'Unexpected error: {e}')
            time.sleep(5)

    def close_channel(self) -> None:
        if self.channel and self.connection:
            self.channel.close()
            self.connection.close()
