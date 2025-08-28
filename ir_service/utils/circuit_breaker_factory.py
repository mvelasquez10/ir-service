from pybreaker import CircuitBreaker, CircuitBreakerListener
from quart import Quart


class CircuitBreakerFactory:

    def __init__(self, app: Quart) -> None:
        self.app: Quart = app
        self.fail_max = int(str(app.config.get(
            'CB_FAIL_MAX')) if app.config.get('CB_FAIL_MAX') else 5)
        self.reset_timeout = int(str(app.config.get(
            'CB_RESET_TIMEOUT_S')) if app.config.get('CB_RESET_TIMEOUT_S') else 60)

    def get_instance(self, name: str) -> CircuitBreaker:
        return CircuitBreaker(fail_max=self.fail_max, reset_timeout=self.reset_timeout, name=name, listeners=[FailListener(self.app)])


class FailListener(CircuitBreakerListener):
    def __init__(self, app: Quart) -> None:
        self.app: Quart = app

    def failure(self, cb, exc) -> None:
        self.app.logger.warn(f'Circuit breaker "{cb.name}" has tripped')
        pass
