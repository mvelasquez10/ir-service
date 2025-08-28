from abc import abstractmethod


class Consumer:
    @abstractmethod
    def start_consuming(self) -> None:
        pass

    @abstractmethod
    def try_server_connection(self):
        pass

    @abstractmethod
    def callback(self, id: str, properties) -> bool:
        pass

    @abstractmethod
    def close_channel(self) -> None:
        pass
