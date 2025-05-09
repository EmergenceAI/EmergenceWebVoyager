# Task Annotation Web Application
A lightweight platform for fast manual annotation of webagents especially tailored for Emergence WebVoyager. 
## Project Structure
```
├── main.py              # FastAPI application
├── templates/
│   ├── login.html      # Login page template
│   └── task.html       # Task annotation page template
├── static/
│   ├── css/
│   │   └── custom.css  # Custom styles
│   └── js/
│       └── task.js     # Client-side JavaScript for task.html
└── pyproject.toml      # Python dependencies
```

### Setup
- install `uv` https://github.com/astral-sh/uv
    - macOS/Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
    - Windows: `powershell -c "irm https://astral.sh/uv/install.ps1 | iex"`
    - Alternatively you can use pip  `pip install uv`
- Create `uv venv --python 3.11` 
- Activate the virtual enviroment: `source .venv/bin/activate` (Windows: `.venv\Scripts\activate`)
- Generate the requirements.txt from toml file: `uv pip compile pyproject.toml -o requirements.txt`
- Install the generated requirements file: `uv pip install -r requirements.txt`

- .env file in AnnotationTool root is needed with the following (sample `.env-example` is included for convenience):
    - TOOL_USERNAME=["ANNOTATOR1", "ANNOTATOR2", "ANNOTATOR3"] #List of userids for the login page
    - TOOL_PASSWORD=STATIC_PASSWORD #static password to be used for login.
    - UPLOAD_TO_GCP=True (Default is False) #If True, the annotation output is also uploaded to preconfigured GCS Bucket
    - OUTPUT_BUCKET_NAME = "GCP BUCKET NAME" (Optional: Only required if UPLOAD_TO_GCP is True)
    - OUTPUT_BUCKET_FOLDER= "FOLDER WITHIN BUCKET" (Optional. Defaults to the root of the bucket)
In addition, the URLs to the input data need to be configured in main.py (get_task_from_gcp, line 64)

Note that to upload results to GCP, either the bucket needs to be available for allUsers to create documents in. Alternately, for a private storage bucket you can set env. variable GOOGLE_APPLICATION_CREDENTIALS with value as path to JSON file with service account access key.
 
## Running the Application
```bash
python main.py
```
Access the application at: http://localhost:5000, redirects to http://localhost:5000/login initially

## Customisations
The video element in the UI allows upto 2x speed control. However, for especially long videos it is useful to have it much higher.
- Use the URL with `videospeed` parameter to change the video replay speed : http://localhost:5000/task?videospeed=10 (10x the normal speed)
- Do not need questions based annotation and a direct binary annotation? Turn off questions based annotation by using URL parameter `questions`. e.g.  http://localhost:5000/task?questions=false
