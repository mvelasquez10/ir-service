from abc import abstractmethod
from typing import Optional

from ir_entities.session_scheme import ProcessStatus, SessionDocument


class Repository:

    @abstractmethod
    def update_session(self, id: str, old_status: ProcessStatus, new_status: ProcessStatus, agent_id: str) -> str:
        pass

    @abstractmethod
    def get_session(self, id: str) -> Optional[SessionDocument]:
        pass

    @abstractmethod
    def get_image_gridfs(self, file_id: str) -> Optional[bytes]:
        pass
