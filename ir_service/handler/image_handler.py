import asyncio
from typing import Optional
from quart import Quart, current_app
from repository.image_repository import Repository
from ir_entities.session_scheme import ImageDocument, ProcessStatus, SceneDocument, SessionDocument
from broker.image_producer import Producer
from utils.repository_factory import RepositoryFactory
from utils.producer_factory import ProducerFactory
from handler import (
    results_handler,
    websocket_handler,
)

app: Quart = current_app
repo: Repository
producer: Producer


def init_image_repo(repository_factory: RepositoryFactory):
    global repo
    repo = repository_factory.get_instance()


def init_image_producer(producer_factory: ProducerFactory):
    global producer
    producer = producer_factory.get_instance()


async def save_image(session_id: str, scene_id: str, doc: ImageDocument) -> str:
    result: str = await repo.create_image(session_id, scene_id, doc)
    if result:
        app.logger.info(f'Image saved with id: {result}')
    return result


async def save_scene(session_id: str, doc: SceneDocument) -> str:
    result: str = await repo.create_scene(session_id, doc)
    if result:
        app.logger.info(f'Scene saved with id: {result}')
    return result


async def save_session(doc: SessionDocument) -> str:
    result: str = await repo.create_session(doc)
    app.logger.info(f'Session saved with id: {result}')
    return result


async def set_session_ready(id: str) -> str:
    result: str = await _update_session_status(id, ProcessStatus.CREATED, ProcessStatus.READY)
    if result:
        await sent_event_and_update(id)
    return result


async def _update_session_status(id: str, old_status: ProcessStatus, new_status: ProcessStatus) -> str:
    try:
        result: str = await repo.update_session_status(id, old_status, new_status)
        if result:
            app.logger.info(f'Session status updated to {
                            new_status.value} with id: {id}')
        return result
    except:
        app.logger.warning(
            f'There was an error setting partial status {new_status} to image with id: {id}')
        return ''


async def get_session_by_id(id: str) -> Optional[SessionDocument]:
    return await repo.get_session(id)


async def _sent_image_event(id: str) -> None:
    await producer.send_image_event(id)
    app.logger.info(f'Image event sent with id: {id}')


async def sent_event_and_update(id: str) -> None:
    await _sent_image_event(id)
    await _update_session_status(id, ProcessStatus.READY, ProcessStatus.WAITING)


async def check_event_not_sent() -> None:
    while True:
        recovery_event_interval_s: int = int(str(app.config.get(
            'RECOVERY_EVENT_INTERVAL_S')) if app.config.get('RECOVERY_EVENT_INTERVAL_S') else 60 * 5)
        if recovery_event_interval_s < 1:
            app.logger.warn(
                'Check missing event loop is less than 1 seconds, exiting loop')
            break

        app.logger.info(f'Starting recovery event loop with and interval in seconds of: {
                        recovery_event_interval_s}')
        try:
            missing_event_id = await repo.get_one_session_by_status(ProcessStatus.READY)
            if missing_event_id:
                app.logger.warn(
                    f'Recovering missing session event with id: {missing_event_id}')
                await sent_event_and_update(missing_event_id)
            else:
                await asyncio.sleep(recovery_event_interval_s)
        except Exception as e:
            await asyncio.sleep(recovery_event_interval_s)

async def save_session_trax_results(custom_id: str, results: dict) -> str:
    id: str = await repo.save_results(custom_id, results)
    if results.get('results_metadata', {}).get('status') == 'completed' and id:
        await _update_session_status(id, ProcessStatus.PROCESSING, ProcessStatus.COMPLETED)
        session = await repo.get_session(id)
        if session:
            filtered_result = await results_handler.filter_results(session)
            await repo.save_filtered_results(id, filtered_result)
            await websocket_handler.send_results_to_websocket(filtered_result)

    return id

async def save_session_tasks_answers(session_id: str, answers: dict) -> str:
    id: str = await repo.save_answers(session_id, answers)
    if id:
        app.logger.info(f'Answers saved in Session: {id}')
    return id
