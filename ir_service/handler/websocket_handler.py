import requests
import logging

from environment import (
    WEB_SOCKET_URL,
    WEB_SOCKET_KEY,
)
SEND_DATA_URL = f'{WEB_SOCKET_URL}/send_data/'
HEADERS = {
    'X-API-KEY': WEB_SOCKET_KEY,
}


async def send_results_to_websocket(results: dict):
    logging.info(f'Sending data to WebSocket, Session: {results.get("session_id")}')
    logging.info(SEND_DATA_URL)
    response = requests.post(SEND_DATA_URL, headers=HEADERS, json=results)
    logging.info(f'WebSocket response status code: {response.status_code}')
