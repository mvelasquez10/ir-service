from utils.configuration import load_config
from utils.circuit_breaker_factory import CircuitBreakerFactory
from utils.producer_factory import ProducerFactory
from utils.repository_factory import RepositoryFactory
from handler.image_handler import check_event_not_sent, init_image_repo, init_image_producer
from controller.image_controller import image_bp
from quart import Quart, Response, jsonify
import os
import logging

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
init_image_producer(ProducerFactory(app, circuit_breaker_factory))


def register_blueprints(app: Quart) -> None:
    app.register_blueprint(image_bp, url_prefix='/api/v1')


@app.before_serving
async def startup() -> None:
    app.add_background_task(check_event_not_sent)


@app.route('/health')
async def health_check() -> Response:
    return jsonify({"health": "OK"})

if __name__ == "__main__":
    register_blueprints(app)
    app.logger.info(f'Starting agent: {app.config.get('AGENT_ID')}')
    app.run(debug=app.config.get('DEBUG'), host="0.0.0.0", port=port)
