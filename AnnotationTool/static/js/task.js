let taskStatus = "";
let showquestions=true;
let videoSpeed=2.5;
let currentTaskIndex = 1;
let task_details="";
document.addEventListener('DOMContentLoaded', function() {
    // Set welcome message
    document.getElementById('submitContainer').title = "Set task status to enable submission"; 
    const urlParams = new URLSearchParams(window.location.search);
    const urlParamQuestions = urlParams.get('questions');
    const urlParamVideoSpeed = urlParams.get('videospeed');
    if (urlParamVideoSpeed) {
        videoSpeed = parseFloat(urlParamVideoSpeed);
    }

    if (urlParamQuestions && urlParamQuestions.toLowerCase() === 'false') {
        showquestions = false;
    }

    document.getElementById('submitBtn').disabled = true;
    const username = document.cookie
        .split('; ')
        .find(row => row.startsWith('username='))
        ?.split('=')[1];
    if (username) {
        document.getElementById('welcomeMessage').textContent = `Welcome ${username}`;
    }


    const taskIndexInput = document.getElementById('taskIndex');
    taskIndexInput.value = currentTaskIndex;

    // Load initial task
    loadTask(currentTaskIndex);

    // Navigation event listeners
    document.getElementById('prevTask').addEventListener('click', function() {
        if (currentTaskIndex > 1) {
            let loadTaskIndex = currentTaskIndex - 1;
            taskIndexInput.value = loadTaskIndex;
            loadTask(loadTaskIndex);
        }
    });

    document.getElementById('nextTask').addEventListener('click', function() {
        let loadTaskIndex = currentTaskIndex + 1;
        taskIndexInput.value = loadTaskIndex;
        loadTask(loadTaskIndex);
    });

    document.getElementById('goToTask').addEventListener('click', function() {
        const newIndex = parseInt(taskIndexInput.value);
        if (newIndex > 0) {
            let loadTaskIndex = newIndex;
            taskIndexInput.value = loadTaskIndex;
            loadTask(loadTaskIndex);
        }
    });

    taskIndexInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            e.preventDefault();
            document.getElementById('goToTask').click();
        }
    });

    // Handle form submission
    document.getElementById('annotationForm').addEventListener('submit', function(e) {
        e.preventDefault();
        submitAnnotation(currentTaskIndex);
    });
});

function loadTask(taskId) {
    fetch(`/retrievetask/${taskId}`)
        .then(response => {
            if (!response.ok) {
                if (response.status === 401) {
                    window.location.href = '/login';
                } else if (response.status === 404) {
                    // Revert to previous valid task index
                    currentTaskIndex = Math.max(1, currentTaskIndex - 1);
                    document.getElementById('taskIndex').value = currentTaskIndex;
                }
            }
            return response.json();
        })
        .then(task => {
            task_details=task;
            currentTaskIndex = taskId;
            // Set task description
            document.getElementById('taskQuestion').textContent = task.Task;
            document.getElementById('timeOfExecution').textContent = task.start_time_of_execution;
            let video=task.video_url;
            let videoContainer=document.getElementById('taskVideo');
            videoContainer.src=video;
            videoContainer.playbackRate = videoSpeed;
            videoContainer.muted=true;
            

            // Clear and rebuild options container
            const optionsContainer = document.getElementById('optionsContainer');
            optionsContainer.innerHTML = '';

            // Add answer section
            const answerSection = document.createElement('div');
            answerSection.className = 'answer-section lead';
            answerSection.innerHTML = `
                <h5 class="section-heading d-inline">Answer from Agent: </h5>
                <p class="mb-4 d-inline">${task.answer}</p>
            `;

            optionsContainer.appendChild(answerSection);
            let final_annotation=document.createElement('div');  
            let annotationSection=document.createElement('div');
            annotationSection.className = "header";

            // Add dropdown for task status
            const statusLabel = document.createElement('label');
            statusLabel.className = 'form-check-label ms-2 largeFont';
            statusLabel.htmlFor = 'taskStatus';
            statusLabel.textContent = 'Overall Task Success';

            const statusSelect = document.createElement('select');
            statusSelect.className = 'form-select ms-2 largeFont';
            statusSelect.id = 'taskStatus';
            const options = ['','Success', 'Failure','Unknown'];
            options.forEach(option => {
                const opt = document.createElement('option');
                opt.value = option;
                opt.textContent = option;
                statusSelect.appendChild(opt);
            });
            
            statusSelect.addEventListener('change', function() {
                taskStatus = this.value;
                console.log(`Task status changed to: ${taskStatus}`);

                if (taskStatus === 'Success' || taskStatus === 'Failure' || taskStatus === 'Unknown') {
                    //Enable Submit button
                    document.getElementById('submitBtn').disabled = false;
                    document.getElementById('submitContainer').title = "Submit annotation"; 
                }
                else{
                    //Disable Submit button
                    document.getElementById('submitContainer').title = "Set task status to enable submission"; 
                    document.getElementById('submitBtn').disabled = true;
                }
            });

            final_annotation.appendChild(statusLabel);
            final_annotation.appendChild(statusSelect);
      
                        
            if (task.questions_for_annotation.length>0  && showquestions) {
                const questionsSection = document.createElement('div');
                questionsSection.className = 'mb-4';
                questionsSection.innerHTML = '<h5 class="section-heading">Questions For Annotation:</h5>';
                

                // Add questions section

                let questions_for_annotation=document.createElement('div');
            
                // Create checkboxes for questions
                task.questions_for_annotation.forEach((question, index) => {
                    const div = document.createElement('div');
                    div.className = 'checkbox-container';
                    const input = document.createElement('input');
                    input.type = 'checkbox';
                    input.className = 'form-check-input';
                    input.id = `question-${index}`;
                    input.value = question;

                    const label = document.createElement('label');
                    label.className = 'form-check-label ms-2';
                    label.htmlFor = `question-${index}`;
                    label.textContent = question;
                     // Add event listener for checkbox state change
                    input.addEventListener('change', function() {
                        const checkboxes = document.querySelectorAll('#optionsContainer input[type="checkbox"]');
                        const questionsStatus = Array.from(checkboxes).map(cb => ({
                            question: cb.value,
                            checked: cb.checked
                        }));
                        const allChecked = questionsStatus.every(qs => qs.checked);
                        if (allChecked) {
                            document.getElementById('taskStatus').value='Success';
                            console.log('All checkboxes are checked');
                        } else {
                            document.getElementById('taskStatus').value='';
                            console.log('Not all checkboxes are checked');
                        }
                        document.getElementById('taskStatus').dispatchEvent(new Event('change'));
                    });

                    div.appendChild(input);
                    div.appendChild(label);
                    questions_for_annotation.appendChild(div);
                });
                questionsSection.appendChild(questions_for_annotation);
                annotationSection.appendChild(questionsSection);
               
            }
       
            annotationSection.appendChild(final_annotation);
           
            optionsContainer.appendChild(annotationSection);

            videoContainer.autoplay = true; // Add this line to make the video auto-play
            document.getElementById('comments').value = '';

            showlogMessage('Task Loaded', 'success');
        })
        .catch(error => {
            console.error('Error loading task:', error);
            showlogMessage('Error loading task: '+taskId, 'error');
        });
        
}

function submitAnnotation(taskId) {
    const checkboxes = document.querySelectorAll('#optionsContainer input[type="checkbox"]');
    const questionsStatus = Array.from(checkboxes).map(cb => ({
        question: cb.value,
        checked: cb.checked
    }));

    const final_annotation=document.getElementById('taskStatus').value;
    const comments = document.getElementById('comments').value;
    if (final_annotation === '') {
        showlogMessage('Select task status', 'warn');
        return;
    }
    if ((final_annotation ==="Unknown" || final_annotation ==="Failure") && comments.trim() === '') {
        showlogMessage('Please provide comments for unsuccessful tasks', 'warn');
        return;
    }
   
    const username = document.cookie
        .split('; ')
        .find(row => row.startsWith('username='))
        ?.split('=')[1];

    const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
 
    task_details["annotations"]=questionsStatus;
    task_details["task_status"]=final_annotation;
    task_details["comments"]=comments;
    task_details["username"]=username;
    task_details["annotation_timestamp"]=timestamp;

    console.log('Submitting annotation:', task_details);
    fetch('/annotatetask', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(task_details)
    })
    .then(response => {
        if (!response.ok) {
            if (response.status === 401) {
                window.location.href = '/login';
            }
            showlogMessage('Error submitting annotation', 'error');
        }
        return response.json();
    })
    .then(result => {
        console.log('Annotation submission result:',result);
        if (result.success) {
            showlogMessage('Annotation Submitted!', 'success');
            
            setTimeout(() => {
               let loadTaskIndex = currentTaskIndex + 1;
                const taskIndexInput = document.getElementById('taskIndex');
                taskIndexInput.value = loadTaskIndex;
                loadTask(loadTaskIndex);
            }, 1500); 

        } else {
            showlogMessage('Error submitting annotation', 'error');
        }
    })
    .catch(error => {
        showlogMessage('Error submitting annotation', 'error');
    });
}

function showlogMessage(message, type) {
    const logMessage = document.getElementById('showlog');
    window.scrollTo({ top: 0, behavior: 'smooth' }); // Scroll to the top of the page smoothly
    logMessage.classList.remove("success", "error", "warn", "fade-out"); // Remove multiple classes
    logMessage.textContent = message;
    if (type ==="success") {
        logMessage.classList.add("success");
    }
    else if (type ==="error") {
        logMessage.classList.add("error");
    }
    else {
        logMessage.classList.add("warn");
    }
    setTimeout(() => {
        logMessage.classList.add("fade-out");
    }, 500); //

   
}