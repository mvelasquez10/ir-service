import io
import json
import urllib.request

from quart import Blueprint, Quart, current_app, jsonify, request
from pybreaker import CircuitBreakerError
from pymongo.errors import ServerSelectionTimeoutError
from handler.image_handler import get_session_by_id, save_image, save_scene, save_session, set_session_ready, save_session_trax_results, save_session_tasks_answers
from PIL import Image
from ir_entities.session_scheme import DeviceDocument, ImageDocument, SceneDocument, SessionDocument

image_bp = Blueprint('image', __name__)
app: Quart = current_app


@image_bp.route('/session/scene/image', methods=['POST'])
async def create_image():
    try:
        form = await request.form
        file = await request.files
        session_id = form.get('session_id')
        scene_id = form.get('scene_id')
        image_request = file.get('image')

        if not session_id or not session_id.isalnum():
            return "Invalid or missing 'session_id'.", 400
        if not scene_id or not scene_id.isalnum():
            return "Invalid or missing 'scene_id'.", 400
        if not image_request:
            return "The file 'image' is mandatory", 400

        allowed_image_mime = str(app.config.get("ALLOWED_IMAGE_MIME"))
        if image_request.mimetype not in allowed_image_mime:
            return f"The alowed mime for the images are: {allowed_image_mime}", 400

        image_bytes = image_request.read()
        with Image.open(io.BytesIO(image_bytes)) as img:
            min_megapixel = int(str(app.config.get("MIN_MEGAPIXELS")))
            width, height = img.size

        total_pixels = width * height
        if total_pixels < (min_megapixel * 1_000_000):
            return f"Image must be at least {min_megapixel} megapixels.", 400

        image = ImageDocument(image_bytes)

        id: str = await save_image(session_id, scene_id, image)

        if id:
            return {"id": f"{id}"}, 202
        else:
            return f"Session id {session_id} with Scene id {scene_id} not found.", 404

    except ServerSelectionTimeoutError as e:
        app.logger.error(e)
        return jsonify({"error": "Service temporarily unavailable"}), 503
    except CircuitBreakerError as e:
        app.logger.error(e)
        return jsonify({"error": "Service temporarily unavailable"}), 503
    except Exception as e:
        app.logger.error(e)
        return jsonify({"error": f"{str(e)}"}), 500


@image_bp.route('/session/scene', methods=['POST'])
async def create_scene():
    try:
        form = await request.form
        session_id = form.get('session_id')
        task_id = form.get('task_id')

        if not session_id or not session_id.isalnum():
            return "Invalid or missing 'session_id'.", 400

        if not task_id:
            return "Invalid or missing 'task_id'.", 400

        scene = SceneDocument(task_id)

        id: str = await save_scene(session_id, scene)

        if id:
            return {"id": f"{id}"}, 202
        else:
            return f"Session id {session_id} not found.", 404

    except ServerSelectionTimeoutError as e:
        app.logger.error(e)
        return jsonify({"error": "Service temporarily unavailable"}), 503
    except CircuitBreakerError as e:
        app.logger.error(e)
        return jsonify({"error": "Service temporarily unavailable"}), 503
    except Exception as e:
        app.logger.error(e)
        return jsonify({"error": f"{str(e)}"}), 500


@image_bp.route('/session', methods=['POST'])
async def create_session():
    try:
        form = await request.form
        store_id = form.get('store_id')
        user_id = form.get('user_id')

        if not store_id or not store_id.isalnum():
            return "Invalid or missing 'store_id'.", 400
        if not user_id or not user_id.isalnum():
            return "Invalid or missing 'user_id'.", 400

        device = DeviceDocument(
           os=form.get('os', ''),
           os_version=form.get('os_version', ''),
           brand=form.get('brand', ''),
           device_id=form.get('device_id', ''),
           device_name=form.get('device_name', ''),
           app_version=form.get('app_version', ''),
           build_number=form.get('build_number', ''),
        )

        session = SessionDocument(
            store_id=store_id,
            user_id=user_id,
            client=form.get('client', ''),
            user=form.get('user', ''),
            store=form.get('store', ''),
            chain=form.get('chain', ''),
            chain_store_code=form.get('chain_store_code', ''),
            device=device,
        )

        id: str = await save_session(session)

        return {"id": f"{id}"}, 202

    except ServerSelectionTimeoutError as e:
        app.logger.error(e)
        return jsonify({"error": "Service temporarily unavailable"}), 503
    except CircuitBreakerError as e:
        app.logger.error(e)
        return jsonify({"error": "Service temporarily unavailable"}), 503
    except Exception as e:
        app.logger.error(e)
        return jsonify({"error": f"{str(e)}"}), 500


@image_bp.route('/session/ready', methods=['POST'])
async def ready_session():
    try:
        form = await request.form
        session_id = form.get('session_id')

        if not session_id or not session_id.isalnum():
            return "Invalid or missing 'session_id'.", 400

        id: str = await set_session_ready(session_id)

        if id:
            return {"id": f"{id}"}, 202
        else:
            return f"Session id {session_id} not found or already .", 404

    except ServerSelectionTimeoutError as e:
        app.logger.error(e)
        return jsonify({"error": "Service temporarily unavailable"}), 503
    except CircuitBreakerError as e:
        app.logger.error(e)
        return jsonify({"error": "Service temporarily unavailable"}), 503
    except Exception as e:
        app.logger.error(e)
        return jsonify({"error": f"{str(e)}"}), 500


@image_bp.route('/session/', methods=['GET'])
async def get_session():
    try:
        data = await request.form
        session_id = data.get('session_id')

        if not session_id or not session_id.isalnum():
            return "Invalid or missing 'session_id'.", 400

        doc: SessionDocument | None = await get_session_by_id(session_id)

        if doc:
            return jsonify(doc.to_dict(True)), 200
        else:
            return f"Session id {session_id} not found.", 404

    except ServerSelectionTimeoutError as e:
        app.logger.error(e)
        return jsonify({"error": "Service temporarily unavailable"}), 503
    except CircuitBreakerError as e:
        app.logger.error(e)
        return jsonify({"error": "Service temporarily unavailable"}), 503
    except Exception as e:
        app.logger.error(e)
        return jsonify({"error": f"{str(e)}"}), 500


@image_bp.route('/session/trax-results', methods=['POST'])
async def session_results():
    try:
        results = {}
        form = await request.json
        results_url = form.get('analysis_result_url')
        session_uid = form.get('session_uid')

        if not results_url or not isinstance(results_url, str):
            return "Invalid or missing key 'analysis_result_url'.", 400

        if not session_uid or not isinstance(session_uid, str):
            return "Invalid or missing key 'session_uid'.", 400

        app.logger.info(form)
        with urllib.request.urlopen(results_url) as url:
            results = json.load(url)

        id: str = await save_session_trax_results(session_uid, results)

        if id:
            return {"id": f"{id}"}, 202
        else:
            return f"Session custom_id {session_uid} not found or already .", 404

    except ServerSelectionTimeoutError as e:
        app.logger.error(e)
        return jsonify({"error": "Service temporarily unavailable"}), 503
    except CircuitBreakerError as e:
        app.logger.error(e)
        return jsonify({"error": "Service temporarily unavailable"}), 503
    except Exception as e:
        app.logger.error(e)
        return jsonify({"error": f"{str(e)}"}), 500


@image_bp.route('/session/save-answers', methods=['POST'])
async def save_answers():
    try:
        form = await request.json
        session_id = form.get('session_id')
        answers = form.get('answers')

        if not session_id or not session_id.isalnum():
            return "Invalid or missing 'session_id'.", 400

        if not answers:
            return "Missing key 'answers'.", 400

        id: str = await save_session_tasks_answers(session_id, answers)

        if id:
            return {"id": f"{id}"}, 202
        else:
            return f"Session id {session_id} not found.", 404

    except ServerSelectionTimeoutError as e:
        app.logger.error(e)
        return jsonify({"error": "Service temporarily unavailable"}), 503
    except CircuitBreakerError as e:
        app.logger.error(e)
        return jsonify({"error": "Service temporarily unavailable"}), 503
    except Exception as e:
        app.logger.error(e)
        return jsonify({"error": f"{str(e)}"}), 500
