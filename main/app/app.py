import base64
import io
import json
import os
import threading
import time
import uuid
from collections import deque
from datetime import datetime
from pathlib import Path

import numpy as np
import requests
from PIL import Image
from flask import Flask, jsonify, request, send_from_directory
from ultralytics import YOLO

app = Flask(__name__)

CLIPS_DIR = Path('/app/clips')
CLIPS_DIR.mkdir(exist_ok=True)
CLIPS_INDEX = CLIPS_DIR / 'index.json'

TRIGGER_CLASSES = {'cell phone'}
CLIP_DURATION_S = 10
FRAME_RATE = 2
BUFFER_SIZE = FRAME_RATE * CLIP_DURATION_S  # 20-frame pre-trigger rolling buffer

OLLAMA_HOST = os.getenv('OLLAMA_HOST', 'http://ollama:11434')
VISION_MODEL = 'moondream'
TEXT_MODEL = 'llama3.2:3b'

model = YOLO(os.path.join(os.path.dirname(__file__), 'best.pt'))

frame_buffer = deque(maxlen=BUFFER_SIZE)

_rec = {'active': False, 'end_time': 0.0, 'frames': [], 'objects': set()}
_rec_lock = threading.Lock()
_index_lock = threading.Lock()


def _load_index():
    if CLIPS_INDEX.exists():
        return json.loads(CLIPS_INDEX.read_text())
    return []


def _save_index(clips):
    with _index_lock:
        CLIPS_INDEX.write_text(json.dumps(clips, indent=2))


def _frame_to_b64(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, format='JPEG', quality=85)
    return base64.b64encode(buf.getvalue()).decode()


def _describe_clip(frames: list) -> str:
    n = len(frames)
    if n == 0:
        return ''
    indices = [int(i * (n - 1) / 4) for i in range(5)] if n >= 5 else list(range(n))
    descriptions = []
    for i in indices:
        try:
            resp = requests.post(f'{OLLAMA_HOST}/api/generate', json={
                'model': VISION_MODEL,
                'prompt': 'Describe what you see in this security camera frame in one concise sentence.',
                'images': [_frame_to_b64(frames[i])],
                'stream': False,
            }, timeout=60)
            if resp.ok:
                text = resp.json().get('response', '').strip()
                if text:
                    descriptions.append(text)
        except Exception as e:
            print(f'[Ollama] frame description failed: {e}')
    return ' '.join(descriptions)


def _save_clip_async(frames: list, objects: set):
    try:
        clip_id = str(uuid.uuid4())[:8]
        ts = datetime.now()
        filename = f"clip_{ts.strftime('%Y%m%d_%H%M%S')}_{clip_id}.mp4"
        clip_path = CLIPS_DIR / filename

        with imageio.get_writer(str(clip_path), fps=FRAME_RATE, macro_block_size=1) as writer:
            for img in frames:
                writer.append_data(np.array(img.convert('RGB')))

        description = _describe_clip(frames)

        clips = _load_index()
        clips.append({
            'id': clip_id,
            'filename': filename,
            'timestamp': ts.isoformat(timespec='seconds'),
            'objects': sorted(objects),
            'description': description or 'No description available.',
        })
        _save_index(clips)
        print(f'[Clip] Saved {filename}: {description[:80]}')
    except Exception as e:
        print(f'[Clip] Error saving clip: {e}')


@app.route('/detect', methods=['POST'])
def detect():
    data = request.json.get('image', '')
    _, encoded = data.split(',', 1)
    img = Image.open(io.BytesIO(base64.b64decode(encoded)))

    results = model(img, verbose=False)[0]
    detections = [
        {'label': results.names[int(box.cls)], 'confidence': round(float(box.conf), 2)}
        for box in results.boxes
    ]
    triggered = {d['label'] for d in detections if d['label'] in TRIGGER_CLASSES}

    with _rec_lock:
        frame_buffer.append(img)
        if triggered and not _rec['active']:
            _rec['active'] = True
            _rec['end_time'] = time.time() + CLIP_DURATION_S
            _rec['frames'] = list(frame_buffer)
            _rec['objects'] = set(triggered)
        elif _rec['active']:
            _rec['frames'].append(img)
            _rec['objects'].update(triggered)
            if time.time() >= _rec['end_time']:
                frames = _rec['frames'][:]
                objects = _rec['objects'].copy()
                _rec['active'] = False
                _rec['frames'] = []
                _rec['objects'] = set()
                threading.Thread(target=_save_clip_async, args=(frames, objects), daemon=True).start()
        recording = _rec['active']

    return jsonify({'detections': detections, 'recording': recording})


@app.route('/clips', methods=['GET'])
def get_clips():
    clips = _load_index()
    return jsonify({'clips': list(reversed(clips))})


@app.route('/clips/file/<filename>')
def serve_clip(filename):
    return send_from_directory(str(CLIPS_DIR), filename)


@app.route('/summarize', methods=['POST'])
def summarize():
    question = (request.json or {}).get('question', 'Summarize the activity.')
    clips = _load_index()
    if not clips:
        return jsonify({'summary': 'No clips have been recorded yet.'})
    recent = clips[-20:]
    context = '\n'.join(
        f"[{c['timestamp']}] Detected: {', '.join(c['objects'])}. {c['description']}"
        for c in recent
    )
    prompt = (
        f"Here are security camera event logs:\n\n{context}\n\n"
        f"Question: {question}"
    )
    try:
        resp = requests.post(f'{OLLAMA_HOST}/api/generate', json={
            'model': TEXT_MODEL,
            'prompt': prompt,
            'stream': False,
        }, timeout=120)
        summary = resp.json().get('response', '').strip() if resp.ok else 'Summary unavailable.'
    except Exception as e:
        summary = f'Could not reach assistant: {e}'
    return jsonify({'summary': summary})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
