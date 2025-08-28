from abc import abstractmethod
from typing import Optional

from ir_entities.session_scheme import ImageDocument, ProcessStatus, SceneDocument, SessionDocument


class Repository:

    @abstractmethod
    async def create_image(self, session_id: str, scene_id: str, image: ImageDocument) -> str:
        pass

    @abstractmethod
    async def create_scene(self, session_id: str, scene: SceneDocument) -> str:
        pass

    @abstractmethod
    async def create_session(self, session: SessionDocument) -> str:
        pass

    @abstractmethod
    async def update_session_status(self, id: str, old_status: ProcessStatus, new_status: ProcessStatus) -> str:
        pass

    @abstractmethod
    async def get_one_session_by_status(self, status: ProcessStatus) -> str:
        pass

    @abstractmethod
    async def get_session(self, id: str) -> Optional[SessionDocument]:
        pass

    @abstractmethod
    async def save_results(self, session_id: str, results: dict) -> str:
        pass

    @abstractmethod
    async def save_filtered_results(self, session_id: str, filtered_results: dict) -> str:
        pass

    @abstractmethod
    async def save_answers(self, session_id: str, answers: dict) -> str:
        pass
