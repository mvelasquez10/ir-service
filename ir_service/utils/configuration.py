from uuid import uuid4
from quart import Quart


def Validate_configuration(app: Quart, name: str, value) -> None:
    if app.config.get(name) is None:
        app.config[name] = value
        print(f"WARNING!!! config {
              name} not set, using default value: {value}")


def load_config(app: Quart) -> None:
    try:
        app.config['AGENT_ID'] = f'ir-service-{uuid4()}'
        app.config.from_pyfile('config.cfg')
    except FileNotFoundError:
        print(f"WARNING!!! config.cfg file not found, using default values.")

    Validate_configuration(app, 'PORT', 5000)
    Validate_configuration(app, 'MIN_MEGAPIXELS', 5)
    Validate_configuration(app, 'MIN_IMAGE_SIZE_MB', 8)
    Validate_configuration(app, 'ALLOWED_IMAGE_MIME', 'image/png, image/jpeg')
    Validate_configuration(app, 'LOG_LEVEL', 'DEBUG')

    app.config.from_prefixed_env()
