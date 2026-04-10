from graphviz import Digraph

# Create ER Diagram
dot = Digraph(comment='Face Recognition Attendance System ER Diagram')
dot.attr(rankdir='TB', bgcolor='white')
dot.attr('node', shape='record', style='filled', fillcolor='lightblue', fontname='Arial')
dot.attr('edge', color='#333333', fontname='Arial', fontsize='10')

# USERS Table
users = '''<
<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="4">
<TR><TD BGCOLOR="#4A90E2" COLSPAN="2"><FONT COLOR="white"><B>USERS</B></FONT></TD></TR>
<TR><TD ALIGN="LEFT">🔑 id</TD><TD ALIGN="LEFT">SERIAL</TD></TR>
<TR><TD ALIGN="LEFT">name</TD><TD ALIGN="LEFT">VARCHAR(100)</TD></TR>
<TR><TD ALIGN="LEFT">email</TD><TD ALIGN="LEFT">VARCHAR(100) UNIQUE</TD></TR>
<TR><TD ALIGN="LEFT">face_encoding</TD><TD ALIGN="LEFT">TEXT</TD></TR>
<TR><TD ALIGN="LEFT">employee_id</TD><TD ALIGN="LEFT">VARCHAR(20)</TD></TR>
<TR><TD ALIGN="LEFT">created_at</TD><TD ALIGN="LEFT">TIMESTAMP</TD></TR>
</TABLE>>'''

# ATTENDANCE Table
attendance = '''<
<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="4">
<TR><TD BGCOLOR="#50C878" COLSPAN="2"><FONT COLOR="white"><B>ATTENDANCE</B></FONT></TD></TR>
<TR><TD ALIGN="LEFT">🔑 id</TD><TD ALIGN="LEFT">SERIAL</TD></TR>
<TR><TD ALIGN="LEFT">🔗 user_id</TD><TD ALIGN="LEFT">INTEGER</TD></TR>
<TR><TD ALIGN="LEFT">date</TD><TD ALIGN="LEFT">DATE</TD></TR>
<TR><TD ALIGN="LEFT">check_in_time</TD><TD ALIGN="LEFT">TIMESTAMP</TD></TR>
<TR><TD ALIGN="LEFT">check_out_time</TD><TD ALIGN="LEFT">TIMESTAMP</TD></TR>
<TR><TD ALIGN="LEFT">working_hours</TD><TD ALIGN="LEFT">INTERVAL</TD></TR>
<TR><TD ALIGN="LEFT">status</TD><TD ALIGN="LEFT">VARCHAR(20)</TD></TR>
</TABLE>>'''

# LEAVE_REQUESTS Table
leave_requests = '''<
<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="4">
<TR><TD BGCOLOR="#FF9800" COLSPAN="2"><FONT COLOR="white"><B>LEAVE_REQUESTS</B></FONT></TD></TR>
<TR><TD ALIGN="LEFT">🔑 id</TD><TD ALIGN="LEFT">SERIAL</TD></TR>
<TR><TD ALIGN="LEFT">🔗 user_id</TD><TD ALIGN="LEFT">INTEGER</TD></TR>
<TR><TD ALIGN="LEFT">leave_type</TD><TD ALIGN="LEFT">VARCHAR(50)</TD></TR>
<TR><TD ALIGN="LEFT">start_date</TD><TD ALIGN="LEFT">DATE</TD></TR>
<TR><TD ALIGN="LEFT">end_date</TD><TD ALIGN="LEFT">DATE</TD></TR>
<TR><TD ALIGN="LEFT">reason</TD><TD ALIGN="LEFT">TEXT</TD></TR>
<TR><TD ALIGN="LEFT">status</TD><TD ALIGN="LEFT">VARCHAR(20)</TD></TR>
<TR><TD ALIGN="LEFT">admin_comment</TD><TD ALIGN="LEFT">TEXT</TD></TR>
</TABLE>>'''

# EMPLOYEE_SALARY Table
employee_salary = '''<
<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="4">
<TR><TD BGCOLOR="#9C27B0" COLSPAN="2"><FONT COLOR="white"><B>EMPLOYEE_SALARY</B></FONT></TD></TR>
<TR><TD ALIGN="LEFT">🔑 id</TD><TD ALIGN="LEFT">SERIAL</TD></TR>
<TR><TD ALIGN="LEFT">🔗 user_id</TD><TD ALIGN="LEFT">INTEGER UNIQUE</TD></TR>
<TR><TD ALIGN="LEFT">base_salary</TD><TD ALIGN="LEFT">DECIMAL(10,2)</TD></TR>
<TR><TD ALIGN="LEFT">late_penalty</TD><TD ALIGN="LEFT">DECIMAL(10,2)</TD></TR>
<TR><TD ALIGN="LEFT">incentives</TD><TD ALIGN="LEFT">DECIMAL(10,2)</TD></TR>
</TABLE>>'''

# SALARY_SLIPS Table
salary_slips = '''<
<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="4">
<TR><TD BGCOLOR="#E91E63" COLSPAN="2"><FONT COLOR="white"><B>SALARY_SLIPS</B></FONT></TD></TR>
<TR><TD ALIGN="LEFT">🔑 id</TD><TD ALIGN="LEFT">SERIAL</TD></TR>
<TR><TD ALIGN="LEFT">🔗 user_id</TD><TD ALIGN="LEFT">INTEGER</TD></TR>
<TR><TD ALIGN="LEFT">month</TD><TD ALIGN="LEFT">INTEGER</TD></TR>
<TR><TD ALIGN="LEFT">year</TD><TD ALIGN="LEFT">INTEGER</TD></TR>
<TR><TD ALIGN="LEFT">base_salary</TD><TD ALIGN="LEFT">DECIMAL</TD></TR>
<TR><TD ALIGN="LEFT">present_days</TD><TD ALIGN="LEFT">INTEGER</TD></TR>
<TR><TD ALIGN="LEFT">late_days</TD><TD ALIGN="LEFT">INTEGER</TD></TR>
<TR><TD ALIGN="LEFT">net_salary</TD><TD ALIGN="LEFT">DECIMAL</TD></TR>
</TABLE>>'''

# Add nodes
dot.node('users', users)
dot.node('attendance', attendance)
dot.node('leave_requests', leave_requests)
dot.node('employee_salary', employee_salary)
dot.node('salary_slips', salary_slips)

# Add relationships
dot.edge('users', 'attendance', label='1:N', color='#50C878', penwidth='2')
dot.edge('users', 'leave_requests', label='1:N', color='#FF9800', penwidth='2')
dot.edge('users', 'employee_salary', label='1:1', color='#9C27B0', penwidth='2')
dot.edge('users', 'salary_slips', label='1:N', color='#E91E63', penwidth='2')

# Render
dot.render('ER_Diagram', format='png', cleanup=True)
print("ER Diagram created: ER_Diagram.png")
