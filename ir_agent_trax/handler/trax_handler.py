import io
import logging
import requests

from ir_entities.session_scheme import ImageDocument, SceneDocument, SessionDocument
from environment import TRAX_PROJECT_NAME, TRAX_API_INPUT_KEY
from handler.repo_handler import get_image_gridfs

VERSION_NUMBER = 'v4'
BASE_URL = f'https://services.traxretail.com/api/{VERSION_NUMBER}/{TRAX_PROJECT_NAME}/sessions/'
HEADERS = {
    'Authorization': f'Auth-Token {TRAX_API_INPUT_KEY}',
}


def send_document_trax(document: SessionDocument) -> bool:
    url = f'{BASE_URL}{document.custom_id}/'
    session_data = {
        'client_session_uid': document.custom_id,
        'store_number': document.store_id,
        'visit_date': document.created.strftime('%Y-%m-%d'),
        'session_start_time': document.created.timestamp(),
        'email_address': f'{document.user}@dummy.com',
        'scenes': []
    }

    for scene in document.scenes:
        scene_data = create_scene(scene, session_data, url)
        if scene_data:
            session_data['scenes'].append(scene_data)

    if not session_data['scenes']:
        return False

    logging.info(f'Creating Session: {document.custom_id}')
    response = requests.put(url, headers=HEADERS, json=session_data)

    return handle_response(response, 'Session')

def create_scene(scene: SceneDocument, session_data: dict, base_url: str) -> dict:
    url = f'{base_url}scenes/{scene.custom_id}/'
    scene_data = {
        **session_data,
        'task_code': scene.task_id,
        'images': []
    }

    for image in scene.images:
        image_data = upload_image(image, scene_data, url)
        if image_data:
            scene_data['images'].append(image_data)

    if not scene_data['images']:
        return {}

    logging.info(f'Creating Scene: {scene.custom_id}')
    response = requests.put(url, headers=HEADERS, json=scene_data)
    if not handle_response(response, 'Scene'):
        return {}

    return {
        'scene_uid': scene.custom_id,
        'task_code': scene.task_id
    }

def upload_image(image: ImageDocument, scene_data: dict, base_url: str) -> dict:
    logging.info(f'Uploading Image: {image.custom_id}')

    image_bytes = get_image_gridfs(image.gridfs_file_id)
    if not image_bytes:
        logging.error(f'Error getting image {image.custom_id} from GridFS')
        return {}

    image_obj = io.BytesIO(image_bytes)
    file = {'file': image_obj}
    image_data = {
        **scene_data,
        'capture_time': image.created.timestamp(),
        'local_tz_offset': -120 # VER COMO OBTENER ESTE VALOR
    }

    url = f'{base_url}images/{image.custom_id}'
    response = requests.put(url, headers=HEADERS, data=image_data, files=file)
    if not handle_response(response, 'Image'):
        return {}

    return {
        'image_uid': image.custom_id,
        'image_capture_time': image.created.timestamp()
    }

def handle_response(response, entity_type) -> bool:
    if response.status_code == 202:
        logging.info(f'{entity_type} created successfully!')
        return True
    elif response.status_code == 409:
        logging.info(f'{entity_type} already sended to Trax, continuing the process.')
        return True
    else:
        logging.error(f'Error creating the {entity_type}. Status code: {response.status_code}. Response: {response.text}')
        return False
