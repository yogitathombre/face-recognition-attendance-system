const API_URL = 'http://localhost:5000';
let stream = null;
let capturedImage = null;
let currentEmployee = null;

// Load employees from database on page load
window.onload = function() {
    loadEmployees();
    loadPendingLeavesCount();
    setInterval(loadPendingLeavesCount, 30000); // Refresh every 30 seconds
};

async function loadEmployees() {
    try {
        const response = await fetch(`${API_URL}/users`);
        const employees = await response.json();
        
        const employeeList = document.getElementById('employeeList');
        employeeList.innerHTML = '<h3>Select Employee</h3>';
        
        employees.forEach((emp, index) => {
            const div = document.createElement('div');
            div.className = 'employee' + (index === 0 ? ' active-emp' : '');
            div.onclick = () => selectEmployee(emp.email, emp.name, 'N/A');
            div.innerHTML = `
                <p style="margin: 0; font-weight: bold; font-size: 15px;">${emp.name}</p>
                <p style="margin: 5px 0 0 0; font-size: 12px; color: #ccc;">${emp.employee_id || ''}</p>
            `;
            employeeList.appendChild(div);
        });
        
        if (employees.length > 0) {
            selectEmployee(employees[0].email, employees[0].name, 'N/A');
        }
    } catch (error) {
        console.error('Error loading employees:', error);
        showMessage('Error loading employees', 'error');
    }
}

function selectEmployee(id, name, dept) {
    currentEmployee = { id, name, dept };
    
    document.getElementById('empId').textContent = id;
    document.getElementById('empName').textContent = name;
    document.getElementById('empDept').textContent = dept;
    
    document.querySelectorAll('.employee').forEach(emp => emp.classList.remove('active-emp'));
    if (event && event.target) {
        event.target.closest('.employee').classList.add('active-emp');
    }
    
    checkEnrollmentStatus(id);
}

async function checkEnrollmentStatus(empId) {
    try {
        const response = await fetch(`${API_URL}/check-enrollment/${empId}`);
        const data = await response.json();
        
        const statusSpan = document.getElementById('faceStatus');
        if (data.enrolled) {
            statusSpan.textContent = 'Enrolled';
            statusSpan.className = 'enrolled';
        } else {
            statusSpan.textContent = 'Not Enrolled';
            statusSpan.className = 'not-enrolled';
        }
    } catch (error) {
        console.error('Error checking enrollment:', error);
    }
}

function openCamera() {
    navigator.mediaDevices.getUserMedia({ video: true })
        .then(s => {
            stream = s;
            document.getElementById('video').srcObject = stream;
            showMessage('Camera opened successfully', 'success');
        })
        .catch(err => {
            showMessage('Camera access denied!', 'error');
        });
}

function captureImage() {
    console.log('Capture button clicked');
    const video = document.getElementById('video');
    const canvas = document.getElementById('canvas');
    
    if (!stream) {
        alert('Please open camera first!');
        showMessage('Please open camera first!', 'error');
        return;
    }
    
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext('2d').drawImage(video, 0, 0);
    capturedImage = canvas.toDataURL('image/jpeg');
    
    console.log('Image captured, length:', capturedImage.length);
    alert('Image captured! Click Save to save to database.');
    showMessage('Image captured! Click Save to save to database.', 'success');
}

async function saveFaceData() {
    console.log('Save button clicked');
    
    if (!capturedImage) {
        alert('Please capture an image first!');
        showMessage('Please capture an image first!', 'error');
        return;
    }
    
    if (!currentEmployee) {
        alert('Please select an employee first!');
        showMessage('Please select an employee first!', 'error');
        return;
    }
    
    alert('Saving to database...');
    showMessage('Saving to database...', 'success');
    
    try {
        const response = await fetch(`${API_URL}/update-face`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                employee_id: currentEmployee.id,
                image: capturedImage
            })
        });
        
        const data = await response.json();
        console.log('Server response:', data);
        
        if (response.ok) {
            alert('Saved to database! ' + currentEmployee.name + ' face enrolled successfully.');
            showMessage('Saved to database! ' + currentEmployee.name + ' face enrolled successfully.', 'success');
            document.getElementById('faceStatus').textContent = 'Enrolled';
            document.getElementById('faceStatus').className = 'enrolled';
            capturedImage = null;
        } else {
            alert('Error: ' + (data.error || 'Save failed'));
            showMessage(data.error || 'Save failed', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Error connecting to server: ' + error.message);
        showMessage('Error connecting to server', 'error');
    }
}

function showMessage(text, type) {
    console.log('showMessage called:', text, type);
    const msgDiv = document.getElementById('message');
    if (!msgDiv) {
        console.error('Message div not found!');
        return;
    }
    msgDiv.textContent = text;
    msgDiv.className = type;
    msgDiv.style.display = 'block';
}

// Search functionality
const searchBox = document.getElementById('searchBox');
if (searchBox) {
    searchBox.addEventListener('input', (e) => {
        const search = e.target.value.toLowerCase();
        document.querySelectorAll('.employee').forEach(emp => {
            const text = emp.textContent.toLowerCase();
            emp.style.display = text.includes(search) ? 'block' : 'none';
        });
    });
}

function showAdminSection(section) {
    document.querySelectorAll('.sidebar li').forEach(li => li.classList.remove('active'));
    
    if (section === 'enrollment') {
        document.getElementById('enrollmentSection').style.display = 'block';
        document.getElementById('employeeList').style.display = 'block';
        document.getElementById('leaveSection').style.display = 'none';
        document.querySelectorAll('.sidebar li')[0].classList.add('active');
    } else if (section === 'leaves') {
        document.getElementById('enrollmentSection').style.display = 'none';
        document.getElementById('employeeList').style.display = 'none';
        document.getElementById('leaveSection').style.display = 'block';
        document.querySelectorAll('.sidebar li')[1].classList.add('active');
        loadAllLeaveRequests();
    }
}

async function loadPendingLeavesCount() {
    try {
        const response = await fetch(`${API_URL}/admin/pending-leaves-count`);
        const data = await response.json();
        const badge = document.getElementById('leaveCount');
        if (data.count > 0) {
            badge.textContent = data.count;
            badge.style.display = 'inline';
        } else {
            badge.style.display = 'none';
        }
    } catch (error) {
        console.error('Error loading pending leaves count:', error);
    }
}

let allLeaves = [];
let currentFilter = 'all';

async function loadAllLeaveRequests() {
    try {
        const response = await fetch(`${API_URL}/admin/leave-requests`);
        allLeaves = await response.json();
        displayLeaves();
    } catch (error) {
        console.error('Error loading leave requests:', error);
        document.getElementById('leaveRequestsBody').innerHTML = 
            '<tr><td colspan="7" style="text-align:center;color:red;">Error loading leave requests</td></tr>';
    }
}

function filterLeaves(status) {
    currentFilter = status;
    document.querySelectorAll('.filter-btn').forEach(btn => btn.classList.remove('active'));
    event.target.classList.add('active');
    displayLeaves();
}

function displayLeaves() {
    const tbody = document.getElementById('leaveRequestsBody');
    
    let filtered = currentFilter === 'all' ? allLeaves : allLeaves.filter(l => l.status === currentFilter);
    
    if (filtered.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" style="text-align:center;">No leave requests found</td></tr>';
        return;
    }
    
    tbody.innerHTML = filtered.map(leave => {
        const statusClass = leave.status === 'approved' ? 'enrolled' : 
                           leave.status === 'rejected' ? 'not-enrolled' : '';
        const actions = leave.status === 'pending' ? `
            <button onclick="approveLeave(${leave.id})" style="background:#4CAF50;color:white;padding:5px 10px;border:none;cursor:pointer;margin-right:5px;">Approve</button>
            <button onclick="rejectLeave(${leave.id})" style="background:#f44336;color:white;padding:5px 10px;border:none;cursor:pointer;">Reject</button>
        ` : '-';
        
        return `
        <tr>
            <td>${leave.employee_name}<br><small>${leave.employee_email}</small></td>
            <td>${leave.leave_type.toUpperCase()}</td>
            <td>${new Date(leave.start_date).toLocaleDateString()}</td>
            <td>${new Date(leave.end_date).toLocaleDateString()}</td>
            <td>${leave.reason}</td>
            <td><span class="${statusClass}">${leave.status.toUpperCase()}</span></td>
            <td>${actions}</td>
        </tr>
    `}).join('');
}

async function approveLeave(leaveId) {
    const comment = prompt('Add comment (optional):');
    await updateLeaveStatus(leaveId, 'approved', comment || 'Approved');
}

async function rejectLeave(leaveId) {
    const comment = prompt('Reason for rejection:');
    if (!comment) {
        alert('Please provide a reason for rejection');
        return;
    }
    await updateLeaveStatus(leaveId, 'rejected', comment);
}

async function updateLeaveStatus(leaveId, status, comment) {
    try {
        const response = await fetch(`${API_URL}/admin/leave-request/${leaveId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ status, admin_comment: comment })
        });
        
        if (response.ok) {
            alert(`Leave request ${status}!`);
            loadAllLeaveRequests();
            loadPendingLeavesCount();
        } else {
            alert('Error updating leave request');
        }
    } catch (error) {
        console.error('Error updating leave request:', error);
        alert('Error updating leave request');
    }
}
