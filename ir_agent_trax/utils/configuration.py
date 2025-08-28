from uuid import uuid4
from quart import Quart


def Validate_configuration(app: Quart, name: str, value):
    if app.config.get(name) is None:
        app.config[name] = value
        print(f"WARNING!!! config {
              name} not set, using default value: {value}")


def load_config(app: Quart):
    try:
        app.config['AGENT_ID'] = f'ir-agent-trax-{uuid4()}'
        app.config.from_pyfile('config.cfg')
    except FileNotFoundError:
        print(f"WARNING!!! config.cfg file not found, using default values.")

    Validate_configuration(app, 'PORT', 5000)
    Validate_configuration(app, 'LOG_LEVEL', 'DEBUG')
    Validate_configuration(app, 'RECOVERY_INTERVAL_S', 60 * 5)

    app.config.from_prefixed_env()
