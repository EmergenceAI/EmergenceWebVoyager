import os
import json
import logging
import requests
from config import ALLOWED_USERS, ALLOWED_PASSWORD, UPLOAD_TO_GCP, OUTPUT_BUCKET_NAME, OUTPUT_BUCKET_FOLDER
from cloud_storage_helper import upload_to_gcs
from datetime import datetime
from typing import Optional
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


def get_task_from_gcp(task_id: int) -> Optional[dict]:
    """Fetch task data from GCP or fallback to local data. task_id is numeric index of the task. 
    
    Response.json should be of the format:
    {
    "Index": 1,
    "Task": "Using the website https://www.allrecipes.com/, provide a recipe for vegetarian lasagna with more than 100 reviews and a rating of at least 4.5 stars suitable for 6 people.",
    "Domain": "Allrecipes",
    "questions_for_annotation": [
        "Is the recipe for vegetarian lasagna?",
        "Does the recipe have more than 100 reviews or ratings (exactly 100 does not meet the requirement)?",
        "Is the rating of the recipe 4.5 stars or greater?",
        "Is the recipe suitable for 6 or more people?",
        "Was the task completed using the website mentioned in the prompt: https://www.allrecipes.com/"
    ],
    "answer": "I found a vegetarian lasagna recipe on Allrecipes called \"Easy Vegetarian Spinach Lasagna.\" It has a 4.6-star rating with 112 reviews and serves 6 people. You can view the recipe here.",
    "task_completion_time_in_seconds": 60,
    "start_time_of_execution": "21022025 22:52:32"
    }
    where answer is the agent answer for the query
    task_completion_time_in_seconds: time taken to complete the task by the agent
    start_time_of_execution: when was the task executed since evaluating some tasks require when it was executed.
    """
    INPUT_DATA_BUCKET_NAME="annotation/Operator"
    task_url_prefix = f"https://storage.googleapis.com/{INPUT_DATA_BUCKET_NAME}/{task_id}/response.json"
    task_video = f"https://storage.googleapis.com/{INPUT_DATA_BUCKET_NAME}/{task_id}/video.mp4"
    
    logger.info(f"Fetching task  {task_url_prefix} and video {task_video} from Cloud Storage")
    # Validate task_id is positive
    if task_id < 1:
        raise HTTPException(status_code=400, detail="Task ID must be positive")

    try:
        response = requests.get(task_url_prefix)
        task_data = json.loads(response.content.decode('utf-8-sig'))
        logger.debug(task_data)
        task_data['video_url'] = task_video
        return task_data
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching task {task_id} from Cloud Storage: {str(e)}")
        raise HTTPException(status_code=404, detail="Task not found")

    
def save_annotation(username: str, task_id: int, annotation_data: dict) -> bool:
    """Save annotation data to GCP or log locally"""

    filename=save_annotation_to_file(username, task_id, annotation_data)
    logger.debug("Upload to GCP Status:", UPLOAD_TO_GCP)
    if UPLOAD_TO_GCP:
        logger.debug("Initiate upload to GCP")
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            gcp_filename = f"{task_id}_{username}_{timestamp}.json"
            if OUTPUT_BUCKET_NAME is None:
                raise ValueError("Environment variable OUTPUT_BUCKET_NAME must be set")
            
            output_file_path = gcp_filename

            if OUTPUT_BUCKET_FOLDER:
                output_file_path = f"{OUTPUT_BUCKET_FOLDER}/{gcp_filename}"

            public_url=upload_to_gcs(OUTPUT_BUCKET_NAME, filename, output_file_path)
            return public_url
        except Exception as e:
            logger.error(f"Error saving annotation to GCP: {str(e)}")
            return None
    return filename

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
        return filepath
    except Exception as e:
        logger.error(f"Error saving annotation to file: {str(e)}")
        return None
    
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
    task_id = data.get("Index")
    url = save_annotation(username, task_id, data)
    if not url:
        raise HTTPException(status_code=500, detail="Failed to save annotation")

    return {"success": True, "url": url}

if __name__ == "__main__":
    try:
        import uvicorn
        logger.info("Starting FastAPI server on port 5000")
        uvicorn.run(app, host="0.0.0.0", port=5000, log_level="debug")
    except Exception as e:
        logger.error(f"Failed to start server: {str(e)}")