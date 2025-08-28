import asyncio
from quart import Quart, current_app
from utils.consumer_factory import ConsumerFactory
from broker.image_consumer import Consumer

app: Quart = current_app
consumer: Consumer


def init_image_consumer(comsumer_factory: ConsumerFactory):
    global consumer
    consumer = comsumer_factory.get_instance()


async def start_consumer() -> None:
    while True:
        try:
            consumer.try_server_connection()
            consumer.start_consuming()
        except Exception as e:
            recovery_interval_s = int(
                str(app.config.get('RECOVERY_INTERVAL_S')))
            app.logger.warn(f'Could not start consumer, got error: "{e}", retrying in {
                            recovery_interval_s}')
            await asyncio.sleep(recovery_interval_s)
