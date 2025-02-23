import os
import json
import logging
import requests
from config import ALLOWED_USERS, ALLOWED_PASSWORD, UPLOAD_TO_GCP, VIDEO_URLS, TASK_DATA_URLS
from datetime import datetime
from typing import Optional
from fastapi import Query
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from google.cloud import storage

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Global storage client cache
_storage_client = None

def get_storage_client():
    """Lazy initialization of GCP storage client"""
    global _storage_client
    if _storage_client is None:
        try:
            _storage_client = storage.Client()
            logger.info("Successfully initialized GCP storage client")
        except Exception as e:
            logger.warning(f"Failed to initialize GCP storage client: {str(e)}")
    return _storage_client

# Fallback task data for development/testing
FALLBACK_TASKS = {
    1: {
        "Task": "Watch the video and identify if the person is walking or running",
        "questions_for_annotation": [
            "Is the person's movement consistent throughout the video?",
            "Are they carrying anything?",
            "Is the lighting adequate for clear visibility?"
        ],
        "answer": "The person is walking at a steady pace"
    },
    2: {
        "Task": "Analyze the conversation and determine the speaker's tone",
        "questions_for_annotation": [
            "Is the speaker's tone formal or informal?",
            "Are there any signs of emotional distress?",
            "Is there background noise affecting clarity?"
        ],
        "answer": "The speaker maintains a formal, professional tone"
    },
    3: {
        "Task": "Evaluate the quality of the product demonstration",
        "questions_for_annotation": [
            "Are all product features clearly demonstrated?",
            "Is the demonstration well-paced?",
            "Is the audio quality sufficient?"
        ],
        "answer": "The demonstration covers key features effectively"
    }
}


def get_task_from_gcp(task_id: int) -> Optional[dict]:
    """Fetch task data from GCP or fallback to local data"""
    task_url_prefix = f"https://storage.googleapis.com/annotationtask/Operator/{task_id}/response.json"
    task_video = f"https://storage.googleapis.com/annotationtask/Operator/{task_id}/video.mp4"
    
    logger.info(f"Fetching task  {task_url_prefix} and video {task_video} from Cloud Storage")
    # Validate task_id is positive
    if task_id < 1:
        raise HTTPException(status_code=400, detail="Task ID must be positive")

    try:
        response = requests.get(task_url_prefix)
        print(response.content)
        task_data = json.loads(response.content.decode('utf-8-sig'))
        print(task_data)
        task_data['video_url'] = task_video
        return task_data
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching task {task_id} from Cloud Storage: {str(e)}")
        raise HTTPException(status_code=404, detail="Task not found")

    
def save_annotation(username: str, task_id: int, annotation_data: dict) -> bool:
    """Save annotation data to GCP or log locally"""

    save_annotation_to_file(username, task_id, annotation_data)
    
    if UPLOAD_TO_GCP:
        print("Uploading to GCP")
        storage_client = get_storage_client()
        if not storage_client:
            logger.error("No storage client available, annotation data logged locally")
            return False
        
    
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{task_id}_{username}_{timestamp}.json"
            OUTPUT_BUCKET = "annotationtask"
            print(f"creating bucket client for {OUTPUT_BUCKET}")
            bucket = storage_client.bucket(OUTPUT_BUCKET)
            blob = bucket.blob(filename)
            print("uploading to GCP")
            blob.upload_from_string(
                json.dumps(annotation_data, indent=2),
                content_type='application/json'
            )
            return True
        except Exception as e:
            logger.error(f"Error saving annotation to GCP: {str(e)}")
            return False

def save_annotation_to_file(username: str, task_id: int, annotation_data: dict) -> bool:
    """Save annotation data to a local file"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{task_id}_{username}_{timestamp}.json"
        directory = "data"

        if not os.path.exists(directory):
            os.makedirs(directory)

        filepath = os.path.join(directory, filename)
        with open(filepath, 'w') as file:
            json.dump(annotation_data, file, indent=2)

        logger.info(f"Annotation data saved locally to {filepath}")
        return True
    except Exception as e:
        logger.error(f"Error saving annotation to file: {str(e)}")
        return False
    
@app.get("/ping")
async def ping():
    """Test endpoint to verify server is running"""
    return {"status": "ok", "message": "Server is running"}

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return RedirectResponse(url="/login")

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
async def login(username: str = Form(...), password: str = Form(...)):
    print(ALLOWED_USERS)
    print(ALLOWED_PASSWORD)
    if (ALLOWED_USERS is None) or (ALLOWED_PASSWORD is None):
        ValueError("Environment variables TOOL_USERNAME and TOOL_PASSWORD must be set")

    if password == ALLOWED_PASSWORD.strip() and username in ALLOWED_USERS:
        response = JSONResponse(content={"success": True})
        response.set_cookie(key="username", value=username)
        return response
    return JSONResponse(content={"success": False, "error": "Invalid credentials"})

@app.get("/task", response_class=HTMLResponse)
async def task_page(request: Request):
    username = request.cookies.get("username")
    if not username:
        return RedirectResponse(url="/login")
    return templates.TemplateResponse("task.html", {"request": request})

@app.get("/retrievetask/{index}")
async def retrieve_task(index: int, request: Request):
    username = request.cookies.get("username")
    if not username:
        raise HTTPException(status_code=401, detail="Unauthorized")

    task = get_task_from_gcp(index)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@app.post("/annotatetask")
async def annotate_task(request: Request):
    username = request.cookies.get("username")
    if not username:
        raise HTTPException(status_code=401, detail="Unauthorized")

    data = await request.json()
    task_id = data.get("task_id")

    if not save_annotation(username, task_id, data):
        raise HTTPException(status_code=500, detail="Failed to save annotation")

    return {"success": True}

if __name__ == "__main__":
    try:
        import uvicorn
        logger.info("Starting FastAPI server on port 5000")
        uvicorn.run(app, host="0.0.0.0", port=5000, log_level="debug")
    except Exception as e:
        logger.error(f"Failed to start server: {str(e)}")