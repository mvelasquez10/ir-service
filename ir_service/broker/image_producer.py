from abc import abstractmethod


class Producer:
    @abstractmethod
    async def send_image_event(self, id) -> None:
        pass

    @abstractmethod
    def try_server_connection(self) -> None:
        pass

    @abstractmethod
    def close_channel(self) -> None:
        pass
