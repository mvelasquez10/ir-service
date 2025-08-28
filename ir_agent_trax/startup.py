from utils.configuration import load_config
from utils.circuit_breaker_factory import CircuitBreakerFactory
from utils.consumer_factory import ConsumerFactory
from utils.repository_factory import RepositoryFactory
import logging
import os
from quart import Quart, jsonify
from handler.consumer_handler import init_image_consumer, start_consumer
from handler.repo_handler import init_image_repo

app = Quart(__name__)

load_config(app)
logging.basicConfig(
    level=logging.getLevelNamesMapping()[str(app.config.get('LOG_LEVEL'))],
    format='[%(asctime)s] [%(process)d] [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S %z'
)

port = int(os.environ.get('PORT', str(app.config.get('PORT'))))

circuit_breaker_factory = CircuitBreakerFactory(app)
init_image_repo(RepositoryFactory(app, circuit_breaker_factory))
init_image_consumer(ConsumerFactory(app, circuit_breaker_factory))


@app.before_serving
async def startup():
    app.add_background_task(start_consumer)


@app.route('/health')
async def health_check():
    return jsonify({"health": "OK"})

if __name__ == "__main__":
    app.logger.info(f'Starting agent: {app.config.get('AGENT_ID')}')
    app.run(debug=app.config.get('DEBUG'), host="0.0.0.0", port=port)
