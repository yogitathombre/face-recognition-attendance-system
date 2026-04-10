const API_URL = 'http://localhost:5000';
let registerStream, recognizeStream;
let capturedRegisterImage, capturedRecognizeImage;

function showTab(tabName) {
    document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.getElementById(tabName).classList.add('active');
    event.target.classList.add('active');
    
    if (tabName === 'register') startRegisterCamera();
    else if (tabName === 'recognize') startRecognizeCamera();
    else if (tabName === 'users') loadUsers();
}

async function startRegisterCamera() {
    const video = document.getElementById('registerVideo');
    registerStream = await navigator.mediaDevices.getUserMedia({ video: true });
    video.srcObject = registerStream;
}

async function startRecognizeCamera() {
    const video = document.getElementById('recognizeVideo');
    recognizeStream = await navigator.mediaDevices.getUserMedia({ video: true });
    video.srcObject = recognizeStream;
}

function captureRegister() {
    const video = document.getElementById('registerVideo');
    const canvas = document.getElementById('registerCanvas');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext('2d').drawImage(video, 0, 0);
    capturedRegisterImage = canvas.toDataURL('image/jpeg');
    showResult('registerResult', 'Photo captured! Fill the form and click Register.', 'success');
}

function captureRecognize() {
    const video = document.getElementById('recognizeVideo');
    const canvas = document.getElementById('recognizeCanvas');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext('2d').drawImage(video, 0, 0);
    capturedRecognizeImage = canvas.toDataURL('image/jpeg');
    recognizeFace();
}

document.getElementById('registerForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    if (!capturedRegisterImage) {
        showResult('registerResult', 'Please capture a photo first!', 'error');
        return;
    }
    
    const name = document.getElementById('name').value;
    const email = document.getElementById('email').value;
    
    try {
        const response = await fetch(`${API_URL}/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, email, image: capturedRegisterImage })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showResult('registerResult', `Success! ${name} registered.`, 'success');
            document.getElementById('registerForm').reset();
            capturedRegisterImage = null;
        } else {
            showResult('registerResult', data.error || 'Registration failed', 'error');
        }
    } catch (error) {
        showResult('registerResult', 'Error connecting to server', 'error');
    }
});

async function recognizeFace() {
    if (!capturedRecognizeImage) return;
    
    try {
        const response = await fetch(`${API_URL}/recognize`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ image: capturedRecognizeImage })
        });
        
        const data = await response.json();
        
        if (data.recognized) {
            showResult('recognizeResult', `Welcome back, ${data.name}! (${data.email})`, 'success');
        } else {
            showResult('recognizeResult', 'Face not recognized', 'error');
        }
    } catch (error) {
        showResult('recognizeResult', 'Error connecting to server', 'error');
    }
}

async function loadUsers() {
    try {
        const response = await fetch(`${API_URL}/users`);
        const users = await response.json();
        
        const usersList = document.getElementById('usersList');
        usersList.innerHTML = users.map(u => `
            <div class="user-card">
                <strong>${u.name}</strong><br>
                ${u.email}<br>
                <small>Registered: ${new Date(u.created_at).toLocaleString()}</small>
            </div>
        `).join('');
    } catch (error) {
        document.getElementById('usersList').innerHTML = '<p class="error">Error loading users</p>';
    }
}

function showResult(elementId, message, type) {
    const element = document.getElementById(elementId);
    element.textContent = message;
    element.className = type;
}

startRegisterCamera();
