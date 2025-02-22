# Task Annotation Web Application
A lightweight platform for manual annotation of webagents suitable Emergence WebVoyager. 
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
- To install extras/dev dependancies: `uv pip install -r pyproject.toml`

- .env file in project root is needed with the following (sample `.env-example` is included for convience):
    - Follow the directions in the sample file
    - You will need to set `AUTOGEN_MODEL_NAME` (for example `gpt-4-turbo-preview`) and `AUTOGEN_MODEL_API_KEY`
    - If you are using a model other than OpenAI, you need to set `AUTOGEN_MODEL_BASE_URL` for example `https://api.groq.com/openai/v1`
    - If you want to use local chrome browser over playwright browser, go to chrome://version/ in chrome, find the path to your profile and set `BROWSER_STORAGE_DIR` to the path value


## Running the Application
1. Install Python 3.10 or higher

2. Install the dependencies:
```bash
pip install fastapi python-multipart uvicorn jinja2
```

3. Run the application:
```bash
python main.py
```

4. Access the application at: http://localhost:5000

## Default Login Credentials
- Username: admin
- Password: admin

## Features
1. User Authentication
   - Login page with username/password
   - Session management

2. Task Annotation Interface
   - Task description display
   - Video player integration
   - Checkbox-based question answering
   - Additional comments section
   - Annotation submission
