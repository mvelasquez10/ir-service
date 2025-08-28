import logging

import grpc
from quart import Quart, current_app

from ir_entities import ir_proto_pb2, ir_proto_pb2_grpc
from ir_entities.session_scheme import SessionDocument
from handler.repo_handler import get_image_gridfs

app: Quart = current_app
channel_connection: str

options: list[tuple[str, int]] = [
    ('grpc.max_send_message_length', 10 * 1024 * 1024),  # 10 MB, adjust as needed
    ('grpc.max_receive_message_length', 10 * 1024 * 1024)  # 10 MB, adjust as needed
]


def init_tc_handler():
    global channel_connection
    host = app.config.get('TC_IR_SERVICE_HOST', 'ir-tc-service')
    port = app.config.get('TC_IR_SERVICE_PORT', '50053')
    channel_connection = f'{host}:{port}'


def send_document_tc(document: SessionDocument) -> bool:
    session_doc = generate_session_doc(document)
    with grpc.insecure_channel(channel_connection, options=options) as channel:
        stub = ir_proto_pb2_grpc.TCIRServiceStub(channel)
        session_response = stub.createSession(session_doc)
        return session_response is not None


def generate_session_doc(document: SessionDocument) -> ir_proto_pb2.SessionDocument:
    session_doc = document.to_proto()
    for scene in session_doc.scenes:
        for image in scene.images:
            image_bytes = get_image_gridfs(image.gridfs_file_id)
            if not image_bytes:
                logging.error(f'Error getting image {
                              image.custom_id} from GridFS')
                continue
            image.image = image_bytes
    return session_doc
