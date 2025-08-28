import asyncio
from typing import Optional
from quart import Quart, current_app
from repository.image_repository import Repository
from utils.repository_factory import RepositoryFactory
from ir_entities.session_scheme import ProcessStatus, SessionDocument

app: Quart = current_app
repo: Repository


def init_image_repo(repository_factory: RepositoryFactory):
    global repo
    repo = repository_factory.get_instance()


def get_session(id: str) -> Optional[SessionDocument]:
    return repo.get_session(id)


def update_session(id: str, old_status: ProcessStatus, new_status: ProcessStatus):
    return repo.update_session(id, old_status, new_status, str(app.config.get('AGENT_ID')))

def get_image_gridfs(file_id: str) -> Optional[bytes]:
    return repo.get_image_gridfs(file_id)
