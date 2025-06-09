document.addEventListener('DOMContentLoaded', function() {
    // Elements
    const indexInput = document.getElementById('index-input');
    const agentSelect = document.getElementById('agent-select');
    const prevBtn = document.getElementById('prev-btn');
    const nextBtn = document.getElementById('next-btn');
    const errorContainer = document.getElementById('error-container');
    const errorMessage = document.getElementById('error-message');
    const loadingContainer = document.getElementById('loading-container');
    const contentContainer = document.getElementById('content-container');
    const taskVideo = document.getElementById('task-video');
    
    // Display elements
    const indexDisplay = document.getElementById('index-display');
    const domainDisplay = document.getElementById('domain-display');
    const taskDisplay = document.getElementById('task-display');
    const startTimeDisplay = document.getElementById('start-time-display');
    const taskStatusDisplay = document.getElementById('task-status-display');
    const answerContainer = document.getElementById('answer-container');
    const annotationsContainer = document.getElementById('annotations-container');
    const commentsDisplay = document.getElementById('comments-display');
    const annotationTimestampDisplay = document.getElementById('annotation-timestamp-display');
    
    // Config
    const MIN_INDEX = 1;
    const MAX_INDEX = 535;
    
    // Initialize application
    function init() {
        // Set default values
        indexInput.value = 1;
        
        // Add event listeners
        indexInput.addEventListener('change', function() {
            validateIndex();
            loadData();
        });
        
        // Add key press event to handle Enter key
        indexInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                validateIndex();
                loadData();
            }
        });
        
        prevBtn.addEventListener('click', navigatePrev);
        nextBtn.addEventListener('click', navigateNext);
        agentSelect.addEventListener('change', loadData);
        
        // Add playback speed controls
        setupPlaybackSpeedControls();
        
        // Initial data load
        loadData();
    }
    
    // Setup playback speed control buttons
    function setupPlaybackSpeedControls() {
        const speedButtons = document.querySelectorAll('.speed-btn');
        if (speedButtons.length > 0) {
            speedButtons.forEach(button => {
                button.addEventListener('click', function() {
                    const speed = parseFloat(this.getAttribute('data-speed'));
                    
                    // Update video playback rate
                    if (taskVideo) {
                        taskVideo.playbackRate = speed;
                    }
                    
                    // Update active button
                    speedButtons.forEach(btn => btn.classList.remove('active'));
                    this.classList.add('active');
                });
            });
        }
    }
    
    // Validate the index input
    function validateIndex() {
        let value = parseInt(indexInput.value);
        
        if (isNaN(value) || value < MIN_INDEX) {
            indexInput.value = MIN_INDEX;
        } else if (value > MAX_INDEX) {
            indexInput.value = MAX_INDEX;
        }
        
        return parseInt(indexInput.value);
    }
    
    // Navigate to previous index
    function navigatePrev() {
        const currentIndex = validateIndex();
        if (currentIndex > MIN_INDEX) {
            indexInput.value = currentIndex - 1;
            loadData();
        }
    }
    
    // Navigate to next index
    function navigateNext() {
        const currentIndex = validateIndex();
        if (currentIndex < MAX_INDEX) {
            indexInput.value = currentIndex + 1;
            loadData();
        }
    }
    
    // Load data from the API
    function loadData() {
        const index = validateIndex();
        const agent = agentSelect.value;
        
        // Show loading state
        errorContainer.classList.add('hidden');
        contentContainer.classList.add('hidden');
        loadingContainer.classList.remove('hidden');
        
        const url = `https://storage.googleapis.com/emergence_webvoyager_annotations/${agent}/${index}.json`;
        fetch(url)
            .then(response => {
                if (!response.ok) {
                    console.log("******************");
                    console.log(response);
                    throw new Error(`Failed to load data (Status: ${response.status})`);
                }
                return response.json();
            })
            .then(data => {
                displayData(data);
            })
            .catch(error => {
                console.error("Fetch Error Details:", error);
                console.error("Error Stack Trace:", error.stack);
                showError(`Error loading data: ${error.message}`);
            });
    }
    
    // Display the fetched data
    function displayData(data) {
        // Basic information
        const currentIndex = validateIndex();
        indexDisplay.textContent = currentIndex;
        domainDisplay.textContent = data.Domain || 'N/A';
        taskDisplay.textContent = data.Task || 'N/A';
        
        // Format date from DDMMYYYY to readable format
        const startTimeStr = data.start_time_of_execution || '';
        if (startTimeStr && startTimeStr.length >= 8) {
            const day = startTimeStr.substring(0, 2);
            const month = startTimeStr.substring(2, 4);
            const year = startTimeStr.substring(4, 8);
            const formattedDate = `${year}-${month}-${day}`;
            startTimeDisplay.textContent = formattedDate;
        } else {
            startTimeDisplay.textContent = 'N/A';
        }
        
        // Task status
        taskStatusDisplay.textContent = data.task_status || 'N/A';
        taskStatusDisplay.className = 'value';
        if (data.task_status === 'Success') {
            taskStatusDisplay.classList.add('success');
        } else if (data.task_status === 'Failure') {
            taskStatusDisplay.classList.add('failure');
        }
        
        // Agent answer
        answerContainer.textContent = data.answer || 'No answer provided';
        
        // Annotations
        annotationsContainer.innerHTML = '';
        if (data.annotations && data.annotations.length > 0) {
            data.annotations.forEach(annotation => {
                const annotationItem = document.createElement('div');
                annotationItem.className = 'annotation-item';
                
                const checkbox = document.createElement('div');
                checkbox.className = annotation.checked ? 'annotation-checkbox checked' : 'annotation-checkbox';
                
                const question = document.createElement('div');
                question.className = 'annotation-question';
                question.textContent = annotation.question || 'No question provided';
                
                annotationItem.appendChild(checkbox);
                annotationItem.appendChild(question);
                annotationsContainer.appendChild(annotationItem);
            });
        } else {
            annotationsContainer.textContent = 'No annotations available';
        }
        
        // Comments and timestamp
        commentsDisplay.textContent = data.comments || 'No comments';
        annotationTimestampDisplay.textContent = data.annotation_timestamp || 'N/A';
        
        // Video
        if (data.video_url) {
            taskVideo.src = data.video_url;
            taskVideo.parentElement.classList.remove('hidden');
            
            // Set playback rate to 3x and ensure it autoplays
            taskVideo.onloadedmetadata = function() {
                taskVideo.playbackRate = 3.0;
                taskVideo.play().catch(e => {
                    console.log('Auto-play failed:', e);
                    // Many browsers require user interaction before autoplay works
                });
            };
        } else {
            taskVideo.src = '';
            taskVideo.parentElement.classList.add('hidden');
        }
        
        // Show content
        loadingContainer.classList.add('hidden');
        contentContainer.classList.remove('hidden');
    }
    
    // Show error message
    function showError(message) {
        errorMessage.textContent = message;
        loadingContainer.classList.add('hidden');
        contentContainer.classList.add('hidden');
        errorContainer.classList.remove('hidden');
    }
    
    // Initialize the application
    init();
});
