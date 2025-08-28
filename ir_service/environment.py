import os
import logging

try:
    WEB_SOCKET_URL = os.getenv('WEB_SOCKET_URL')
    WEB_SOCKET_KEY = os.getenv('WEB_SOCKET_KEY')

except Exception as e:
    logging.error(f'An error occurred while accessing environment variables: {e}')
