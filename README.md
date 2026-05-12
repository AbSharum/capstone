# Private Eye

AI-powered security camera dashboard with object detection, automatic clip recording, and local language model descriptions.

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running
- NVIDIA GPU optional (speeds up model inference; CPU works too)
- Webcam connected to the machine running the browser

## Setup

### 1. Clone the repo

```bash
git clone <repo-url>
cd capstone
```

### 2. Add the trained model

Copy the trained YOLOv8 weights into the Flask app directory:

```
object detection/runs/train/weights/best.pt  →  main/app/best.pt
```

### 3. Build and start all services

```powershell
cd main
docker-compose up --build
```

This starts:
| Service | URL | Purpose |
|---|---|---|
| Nginx | http://127.0.0.1 | Frontend dashboard |
| Flask + Gunicorn | internal :8000 | Object detection API |
| Ollama | internal :11434 | Local AI models |
| Spacedrive | http://127.0.0.1:8080 | Clip file browser |
| MariaDB | internal :3306 | Database |

> **Note:** Use `http://127.0.0.1` instead of `http://localhost` on Windows — WSL2 networking can intercept `localhost` before Docker.

### 4. Pull the AI models (first run only)

Wait for all containers to start, then pull both models:

```powershell
# Vision model — describes individual clip frames (~1.7 GB)
docker exec main-ollama-1 ollama pull moondream

# Text model — answers chat questions about clip history (~2 GB)
docker exec main-ollama-1 ollama pull llama3.2:3b
```

Models are stored in the `ollama_data` Docker volume and only need to be pulled once.

### 5. Open the dashboard

Go to **http://127.0.0.1** in your browser and allow camera access when prompted.

## Usage

### Object detection
The live webcam feed runs YOLOv8 detection at 2 fps. Detected objects appear as labels in the top-right corner.

### Clip recording
When a **person** or **cell phone** is detected, a 10-second clip is automatically recorded. A blinking **REC** badge appears at the top-center of the feed while recording.

After saving, Moondream describes 5 sampled frames from the clip in the background.

### Clips panel
Click the **camera icon** (bottom-left) to open the clips panel. Each clip shows:
- Timestamp and detected objects
- Video player
- AI-generated description

Use the **trash icon** in the panel header to delete all clips.

### Chat assistant
Click the **chat icon** (bottom-right) to open the assistant. Type any question about recorded activity — e.g.:
- *"What happened today?"*
- *"What is the most prominent object in the clips?"*
- *"Summarize recent activity"*

### Spacedrive file browser
Go to **http://127.0.0.1:8080** and log in with `admin` / `password`. Add `/clips` as a library location to browse recorded clip files directly.

## Stopping

```powershell
docker-compose down
```

To also remove all stored clips, database data, and downloaded models:

```powershell
docker-compose down -v
```
