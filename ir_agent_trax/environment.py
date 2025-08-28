import os
import logging

try:
    TRAX_PROJECT_NAME = os.getenv('TRAX_PROJECT_NAME')
    TRAX_API_INPUT_KEY = os.getenv('TRAX_API_INPUT_KEY')
    TRAX_API_OUTPUT_KEY = os.getenv('TRAX_API_OUTPUT_KEY')

except Exception as e:
    logging.error(f'An error occurred while accessing environment variables: {e}')
