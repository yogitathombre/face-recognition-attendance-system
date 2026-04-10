const API_URL = 'http://localhost:5000';
let stream = null;
let capturedImage = null;
let currentUser = null;

// Load user info
window.onload = async function() {
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    if (user.email) {
        currentUser = user;
        
        // Fetch actual email if logged in with employee ID
        let actualEmail = user.email;
        try {
            const response = await fetch(`${API_URL}/users`);
            const employees = await response.json();
            const emp = employees.find(e => e.email === user.email || e.employee_id === user.email);
            if (emp) {
                actualEmail = emp.email;
                currentUser.email = actualEmail;
                const displayName = emp.name;
                
                document.getElementById('userName').textContent = displayName;
                const welcomeEl = document.getElementById('welcomeMessage');
                if (welcomeEl) {
                    welcomeEl.textContent = 'Welcome, ' + displayName + '!';
                }
            }
        } catch (error) {
            document.getElementById('userName').textContent = user.email.split('@')[0];
        }
        
        loadTodayStatus(actualEmail);
        loadMonthlySummary(actualEmail);
        loadAttendanceLog(actualEmail);
        initializeSalaryControls();
    }
};

function initializeSalaryControls() {
    const now = new Date();
    const currentMonth = now.getMonth() + 1;
    const currentYear = now.getFullYear();
    
    // Set current month
    document.getElementById('salaryMonth').value = currentMonth;
    
    // Populate years (current and previous 2 years)
    const yearSelect = document.getElementById('salaryYear');
    for (let i = 0; i < 3; i++) {
        const year = currentYear - i;
        const option = document.createElement('option');
        option.value = year;
        option.textContent = year;
        if (i === 0) option.selected = true;
        yearSelect.appendChild(option);
    }
}

function showSection(section) {
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    document.querySelectorAll('.sidebar li').forEach(li => li.classList.remove('active'));
    
    if (section === 'dashboard') {
        document.getElementById('dashboard-section').classList.add('active');
        document.querySelectorAll('.sidebar li')[0].classList.add('active');
        if (currentUser) {
            loadTodayStatus(currentUser.email);
            loadMonthlySummary(currentUser.email);
        }
    } else if (section === 'attendance-log') {
        document.getElementById('attendance-log-section').classList.add('active');
        document.querySelectorAll('.sidebar li')[1].classList.add('active');
        if (currentUser) loadAttendanceLog(currentUser.email);
    } else if (section === 'salary') {
        document.getElementById('salary-section').classList.add('active');
        document.querySelectorAll('.sidebar li')[2].classList.add('active');
        if (currentUser) loadSalaryDetails();
    } else if (section === 'leave') {
        document.getElementById('leave-section').classList.add('active');
        document.querySelectorAll('.sidebar li')[3].classList.add('active');
        if (currentUser) loadLeaveRequests();
    }
}

async function loadTodayStatus(employeeId) {
    try {
        const response = await fetch(`${API_URL}/employee/today-status/${employeeId}`);
        const data = await response.json();
        
        const statusDiv = document.getElementById('todayStatus');
        
        if (data.checked_in) {
            const checkInTime = new Date(data.check_in_time).toLocaleTimeString();
            const checkOutTime = data.check_out_time ? new Date(data.check_out_time).toLocaleTimeString() : 'Not yet';
            const statusClass = data.status === 'late' ? 'status-late' : data.status === 'half_day' ? 'status-half' : 'status-present';
            
            statusDiv.innerHTML = `
                <div class="status-grid">
                    <div class="status-item">
                        <span class="label">Check-In:</span>
                        <span class="value">${checkInTime}</span>
                    </div>
                    <div class="status-item">
                        <span class="label">Check-Out:</span>
                        <span class="value">${checkOutTime}</span>
                    </div>
                    <div class="status-item">
                        <span class="label">Working Hours:</span>
                        <span class="value">${data.working_hours} hrs</span>
                    </div>
                    <div class="status-item">
                        <span class="label">Status:</span>
                        <span class="value ${statusClass}">${data.status.toUpperCase()}</span>
                    </div>
                </div>
            `;
        } else {
            statusDiv.innerHTML = `
                <p style="text-align: center; color: #f44336; font-weight: bold;">Not Checked In Today</p>
                <p style="text-align: center;">Please use Face Scan to check in</p>
            `;
        }
    } catch (error) {
        console.error('Error loading today status:', error);
        document.getElementById('todayStatus').innerHTML = '<p style="color: red;">Error loading status</p>';
    }
}

async function loadMonthlySummary(employeeId) {
    try {
        const response = await fetch(`${API_URL}/employee/monthly-summary/${employeeId}`);
        const data = await response.json();
        
        const summaryDiv = document.getElementById('monthlySummary');
        
        summaryDiv.innerHTML = `
            <div class="summary-grid">
                <div class="summary-item">
                    <span class="label">Total Working Days:</span>
                    <span class="value">${data.total_working_days}</span>
                </div>
                <div class="summary-item">
                    <span class="label">Present Days:</span>
                    <span class="value" style="color: #4CAF50;">${data.present_days}</span>
                </div>
                <div class="summary-item">
                    <span class="label">Late Days:</span>
                    <span class="value" style="color: #FF9800;">${data.late_days}</span>
                </div>
                <div class="summary-item">
                    <span class="label">Half Days:</span>
                    <span class="value" style="color: #2196F3;">${data.half_days}</span>
                </div>
                <div class="summary-item">
                    <span class="label">Absent Days:</span>
                    <span class="value" style="color: #f44336;">${data.absent_days}</span>
                </div>
                <div class="summary-item">
                    <span class="label">Attendance %:</span>
                    <span class="value" style="color: #4CAF50; font-weight: bold;">${data.attendance_percentage}%</span>
                </div>
            </div>
        `;
    } catch (error) {
        console.error('Error loading monthly summary:', error);
        document.getElementById('monthlySummary').innerHTML = '<p style="color: red;">Error loading summary</p>';
    }
}

async function loadAttendanceLog(employeeId) {
    console.log('Loading attendance for:', employeeId);
    try {
        const url = `${API_URL}/employee/attendance-log/${employeeId}`;
        console.log('Fetching:', url);
        const response = await fetch(url);
        console.log('Response status:', response.status);
        const data = await response.json();
        console.log('Data received:', data);
        
        const tbody = document.getElementById('attendanceBody');
        
        if (data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;">No attendance records found</td></tr>';
            return;
        }
        
        tbody.innerHTML = data.map(record => {
            const statusClass = record.status === 'late' ? 'status-late' : 
                               record.status === 'half_day' ? 'status-half' : 
                               record.status === 'absent' ? 'status-absent' : 'status-present';
            return `
            <tr>
                <td>${new Date(record.date).toLocaleDateString()}</td>
                <td>${record.employee_name}</td>
                <td>${record.check_in !== '-' ? new Date(record.check_in).toLocaleTimeString() : '-'}</td>
                <td>${record.check_out !== '-' ? new Date(record.check_out).toLocaleTimeString() : '-'}</td>
                <td>${record.working_hours}</td>
                <td><span class="${statusClass}">${record.status.toUpperCase()}</span></td>
            </tr>
        `}).join('');
    } catch (error) {
        console.error('Error:', error);
        document.getElementById('attendanceBody').innerHTML = 
            '<tr><td colspan="6" style="text-align:center;color:red;">Error loading attendance log</td></tr>';
    }
}

async function loadSalaryDetails() {
    if (!currentUser) return;
    
    const month = document.getElementById('salaryMonth').value;
    const year = document.getElementById('salaryYear').value;
    
    try {
        const response = await fetch(`${API_URL}/employee/salary-calculation/${currentUser.email}?month=${month}&year=${year}`);
        const data = await response.json();
        
        const breakdownDiv = document.getElementById('salaryBreakdown');
        
        breakdownDiv.innerHTML = `
            <h3>Salary Breakdown for ${getMonthName(month)} ${year}</h3>
            
            <div class="salary-section">
                <h4>Attendance Summary</h4>
                <table class="salary-table">
                    <tr>
                        <td>Total Working Days:</td>
                        <td>${data.total_working_days}</td>
                    </tr>
                    <tr>
                        <td>Present Days:</td>
                        <td>${data.present_days}</td>
                    </tr>
                    <tr>
                        <td>Late Days:</td>
                        <td>${data.late_days}</td>
                    </tr>
                    <tr>
                        <td>Half Days:</td>
                        <td>${data.half_days}</td>
                    </tr>
                    <tr>
                        <td>Absent Days:</td>
                        <td>${data.absent_days}</td>
                    </tr>
                    <tr>
                        <td>Attendance Percentage:</td>
                        <td><strong>${data.attendance_percentage}%</strong></td>
                    </tr>
                </table>
            </div>
            
            <div class="salary-section">
                <h4>Salary Calculation</h4>
                <table class="salary-table">
                    <tr>
                        <td>Base Salary:</td>
                        <td>₹ ${data.base_salary.toFixed(2)}</td>
                    </tr>
                    <tr>
                        <td>Per Day Salary:</td>
                        <td>₹ ${data.per_day_salary.toFixed(2)}</td>
                    </tr>
                    <tr>
                        <td>Earned Salary:</td>
                        <td>₹ ${data.earned_salary.toFixed(2)}</td>
                    </tr>
                    <tr style="color: #f44336;">
                        <td>Late Penalty Deduction:</td>
                        <td>- ₹ ${data.late_deduction.toFixed(2)}</td>
                    </tr>
                    <tr style="color: #f44336;">
                        <td>Total Deductions:</td>
                        <td>- ₹ ${data.total_deductions.toFixed(2)}</td>
                    </tr>
                    <tr style="color: #4CAF50;">
                        <td>Incentives:</td>
                        <td>+ ₹ ${data.incentives.toFixed(2)}</td>
                    </tr>
                    <tr class="net-salary">
                        <td><strong>Net Salary:</strong></td>
                        <td><strong>₹ ${data.net_salary.toFixed(2)}</strong></td>
                    </tr>
                </table>
            </div>
        `;
        
        document.getElementById('salaryActions').style.display = 'block';
    } catch (error) {
        console.error('Error loading salary details:', error);
        document.getElementById('salaryBreakdown').innerHTML = '<p style="color: red;">Error loading salary details</p>';
    }
}

async function generateSalarySlip() {
    if (!currentUser) return;
    
    const month = parseInt(document.getElementById('salaryMonth').value);
    const year = parseInt(document.getElementById('salaryYear').value);
    
    try {
        const response = await fetch(`${API_URL}/employee/generate-salary-slip/${currentUser.email}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ month, year })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            alert('Salary slip generated successfully!');
            // Download the file
            window.open(`${API_URL}${data.download_url}`, '_blank');
        } else {
            alert('Error: ' + data.error);
        }
    } catch (error) {
        console.error('Error generating salary slip:', error);
        alert('Error generating salary slip: ' + error.message);
    }
}

function getMonthName(month) {
    const months = ['', 'January', 'February', 'March', 'April', 'May', 'June',
                    'July', 'August', 'September', 'October', 'November', 'December'];
    return months[parseInt(month)];
}

async function startScan() {
    const statusText = document.getElementById('statusText');
    const cameraBox = document.getElementById('cameraBox');
    const scanBtn = document.getElementById('scanBtn');
    
    statusText.textContent = 'Opening camera...';
    cameraBox.style.display = 'block';
    
    try {
        stream = await navigator.mediaDevices.getUserMedia({ video: true });
        document.getElementById('video').srcObject = stream;
        
        statusText.textContent = 'Camera ready. Capturing...';
        scanBtn.textContent = 'Scanning...';
        scanBtn.disabled = true;
        
        setTimeout(() => {
            captureAndRecognize();
        }, 2000);
        
    } catch (err) {
        statusText.textContent = 'Camera access denied!';
        alert('Please allow camera access to check in.');
    }
}

async function captureAndRecognize() {
    const video = document.getElementById('video');
    const canvas = document.getElementById('canvas');
    const statusText = document.getElementById('statusText');
    
    console.log('captureAndRecognize called');
    
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext('2d').drawImage(video, 0, 0);
    capturedImage = canvas.toDataURL('image/jpeg');
    
    console.log('Image captured, length:', capturedImage.length);
    statusText.textContent = 'Recognizing face...';
    
    try {
        console.log('Sending request to:', `${API_URL}/recognize`);
        const response = await fetch(`${API_URL}/recognize`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                image: capturedImage,
                email: currentUser ? currentUser.email : null
            })
        });
        
        console.log('Response status:', response.status);
        const data = await response.json();
        console.log('Response data:', data);
        
        if (data.recognized) {
            const attendance = data.attendance || {};
            let message = `Welcome ${data.name}!\n`;
            
            if (attendance.status === 'checked_in') {
                message += `Check-in: ${new Date(attendance.check_in_time).toLocaleTimeString()}`;
                if (attendance.attendance_status) {
                    message += `\nStatus: ${attendance.attendance_status.toUpperCase()}`;
                }
            } else if (attendance.status === 'checked_out') {
                message += `Check-out: ${new Date(attendance.check_out_time).toLocaleTimeString()}`;
                if (attendance.attendance_status) {
                    message += `\nFinal Status: ${attendance.attendance_status.toUpperCase()}`;
                }
            } else if (attendance.status === 'already_marked') {
                message += 'Attendance already marked for today';
            } else {
                message += 'Face recognized';
            }
            
            statusText.textContent = 'Checked In Successfully!';
            statusText.style.color = '#4CAF50';
            alert(message);
            
            logAttendance(data.name, attendance);
            
            // Reload today's status and monthly summary
            if (currentUser) {
                loadTodayStatus(currentUser.email);
                loadMonthlySummary(currentUser.email);
            }
            
            if (stream) {
                stream.getTracks().forEach(track => track.stop());
            }
            document.getElementById('cameraBox').style.display = 'none';
            document.getElementById('scanBtn').textContent = 'Check In Again';
            document.getElementById('scanBtn').disabled = false;
            
        } else {
            statusText.textContent = 'Face not recognized!';
            statusText.style.color = '#f44336';
            alert(`Face not recognized. Distance: ${data.min_distance}. Please contact admin to enroll your face.`);
            
            if (stream) {
                stream.getTracks().forEach(track => track.stop());
            }
            document.getElementById('cameraBox').style.display = 'none';
            document.getElementById('scanBtn').textContent = 'Try Again';
            document.getElementById('scanBtn').disabled = false;
        }
        
    } catch (error) {
        console.error('Error:', error);
        statusText.textContent = 'Error connecting to server';
        alert('Error: ' + error.message);
        document.getElementById('scanBtn').disabled = false;
    }
}

function logAttendance(name, attendance) {
    const now = new Date();
    const time = now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    
    let statusMsg = '';
    if (attendance && attendance.status === 'checked_in') {
        statusMsg = `✔ Checked In - ${new Date(attendance.check_in_time).toLocaleTimeString()}`;
    } else if (attendance && attendance.status === 'checked_out') {
        statusMsg = `✔ Checked Out - ${new Date(attendance.check_out_time).toLocaleTimeString()}`;
    } else if (attendance && attendance.status === 'already_marked') {
        statusMsg = `⚠ Attendance Already Marked`;
    } else {
        statusMsg = `✔ Face Recognized - ${time}`;
    }
    
    const activityLog = document.getElementById('activityLog');
    activityLog.innerHTML = `
        <div class="activity">${statusMsg}</div>
        <div class="activity">✔ Employee: ${name}</div>
    `;
}

function logout() {
    localStorage.removeItem('user');
    window.location.href = 'login.html';
}

async function submitLeaveRequest(event) {
    event.preventDefault();
    
    if (!currentUser) return;
    
    const leaveType = document.getElementById('leaveType').value;
    const startDate = document.getElementById('startDate').value;
    const endDate = document.getElementById('endDate').value;
    const reason = document.getElementById('leaveReason').value;
    
    try {
        const response = await fetch(`${API_URL}/leave-request`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                email: currentUser.email,
                leave_type: leaveType,
                start_date: startDate,
                end_date: endDate,
                reason: reason
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            alert('Leave request submitted successfully!');
            document.getElementById('leaveType').value = 'sick';
            document.getElementById('startDate').value = '';
            document.getElementById('endDate').value = '';
            document.getElementById('leaveReason').value = '';
            loadLeaveRequests();
        } else {
            alert('Error: ' + data.error);
        }
    } catch (error) {
        console.error('Error submitting leave request:', error);
        alert('Error submitting leave request');
    }
}

async function loadLeaveRequests() {
    if (!currentUser) return;
    
    try {
        const response = await fetch(`${API_URL}/leave-requests/${currentUser.email}`);
        const data = await response.json();
        
        const tbody = document.getElementById('leaveBody');
        
        if (data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;">No leave requests found</td></tr>';
            return;
        }
        
        tbody.innerHTML = data.map(leave => {
            const statusClass = leave.status === 'approved' ? 'status-present' : 
                               leave.status === 'rejected' ? 'status-absent' : 'status-half';
            return `
            <tr>
                <td>${leave.leave_type.toUpperCase()}</td>
                <td>${new Date(leave.start_date).toLocaleDateString()}</td>
                <td>${new Date(leave.end_date).toLocaleDateString()}</td>
                <td>${leave.reason}</td>
                <td><span class="${statusClass}">${leave.status.toUpperCase()}</span></td>
                <td>${leave.admin_comment || '-'}</td>
            </tr>
        `}).join('');
    } catch (error) {
        console.error('Error loading leave requests:', error);
        document.getElementById('leaveBody').innerHTML = 
            '<tr><td colspan="6" style="text-align:center;color:red;">Error loading leave requests</td></tr>';
    }
}
