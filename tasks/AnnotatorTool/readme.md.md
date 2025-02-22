# Task Annotation Web Application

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
│       └── task.js     # Client-side JavaScript
└── pyproject.toml      # Python dependencies
```

## Dependencies
Required Python packages:
- fastapi
- python-multipart
- uvicorn
- jinja2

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

## Customization
The application uses Bootstrap dark theme from Replit CDN:
```html
<link href="https://cdn.replit.com/agent/bootstrap-agent-dark-theme.min.css" rel="stylesheet">
```

Custom styles are defined in `static/css/custom.css` for additional theming.