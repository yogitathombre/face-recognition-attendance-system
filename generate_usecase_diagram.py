from graphviz import Digraph

# Create Use Case Diagram
dot = Digraph(comment='Face Recognition Attendance System - Use Case Diagram')
dot.attr(rankdir='LR', bgcolor='white', splines='ortho')
dot.attr('node', fontname='Arial', fontsize='11')

# Actors
dot.node('employee', '👤\nEmployee', shape='box', style='rounded,filled', fillcolor='#E3F2FD', width='1.5')
dot.node('admin', '👨‍💼\nAdmin', shape='box', style='rounded,filled', fillcolor='#FFF3E0', width='1.5')
dot.node('system', '🤖\nSystem', shape='box', style='rounded,filled', fillcolor='#F3E5F5', width='1.5')

# Use Cases - Employee
with dot.subgraph(name='cluster_employee') as c:
    c.attr(label='Employee Use Cases', style='rounded', color='#2196F3', fontsize='12', fontname='Arial Bold')
    c.node('uc1', 'Face Check-In/Out', shape='ellipse', style='filled', fillcolor='#BBDEFB')
    c.node('uc2', 'View Today Status', shape='ellipse', style='filled', fillcolor='#BBDEFB')
    c.node('uc3', 'View Attendance Log', shape='ellipse', style='filled', fillcolor='#BBDEFB')
    c.node('uc4', 'View Monthly Summary', shape='ellipse', style='filled', fillcolor='#BBDEFB')
    c.node('uc5', 'Apply for Leave', shape='ellipse', style='filled', fillcolor='#BBDEFB')
    c.node('uc6', 'View Leave Status', shape='ellipse', style='filled', fillcolor='#BBDEFB')
    c.node('uc7', 'View Salary Details', shape='ellipse', style='filled', fillcolor='#BBDEFB')
    c.node('uc8', 'Download Salary Slip', shape='ellipse', style='filled', fillcolor='#BBDEFB')

# Use Cases - Admin
with dot.subgraph(name='cluster_admin') as c:
    c.attr(label='Admin Use Cases', style='rounded', color='#FF9800', fontsize='12', fontname='Arial Bold')
    c.node('uc9', 'Enroll Employee Face', shape='ellipse', style='filled', fillcolor='#FFE0B2')
    c.node('uc10', 'Update Face Data', shape='ellipse', style='filled', fillcolor='#FFE0B2')
    c.node('uc11', 'View All Employees', shape='ellipse', style='filled', fillcolor='#FFE0B2')
    c.node('uc12', 'View Leave Requests', shape='ellipse', style='filled', fillcolor='#FFE0B2')
    c.node('uc13', 'Approve/Reject Leave', shape='ellipse', style='filled', fillcolor='#FFE0B2')
    c.node('uc14', 'View Pending Alerts', shape='ellipse', style='filled', fillcolor='#FFE0B2')

# Use Cases - System
with dot.subgraph(name='cluster_system') as c:
    c.attr(label='System Use Cases', style='rounded', color='#9C27B0', fontsize='12', fontname='Arial Bold')
    c.node('uc15', 'Face Recognition', shape='ellipse', style='filled', fillcolor='#E1BEE7')
    c.node('uc16', 'Calculate Attendance', shape='ellipse', style='filled', fillcolor='#E1BEE7')
    c.node('uc17', 'Calculate Salary', shape='ellipse', style='filled', fillcolor='#E1BEE7')
    c.node('uc18', 'Generate PDF', shape='ellipse', style='filled', fillcolor='#E1BEE7')
    c.node('uc19', 'Send Notifications', shape='ellipse', style='filled', fillcolor='#E1BEE7')

# Employee connections
dot.edge('employee', 'uc1', color='#2196F3', penwidth='2')
dot.edge('employee', 'uc2', color='#2196F3')
dot.edge('employee', 'uc3', color='#2196F3')
dot.edge('employee', 'uc4', color='#2196F3')
dot.edge('employee', 'uc5', color='#2196F3', penwidth='2')
dot.edge('employee', 'uc6', color='#2196F3')
dot.edge('employee', 'uc7', color='#2196F3')
dot.edge('employee', 'uc8', color='#2196F3')

# Admin connections
dot.edge('admin', 'uc9', color='#FF9800', penwidth='2')
dot.edge('admin', 'uc10', color='#FF9800')
dot.edge('admin', 'uc11', color='#FF9800')
dot.edge('admin', 'uc12', color='#FF9800', penwidth='2')
dot.edge('admin', 'uc13', color='#FF9800', penwidth='2')
dot.edge('admin', 'uc14', color='#FF9800')

# System connections (includes/extends)
dot.edge('uc1', 'uc15', label='<<include>>', style='dashed', color='#9C27B0')
dot.edge('uc15', 'uc16', label='<<include>>', style='dashed', color='#9C27B0')
dot.edge('uc7', 'uc17', label='<<include>>', style='dashed', color='#9C27B0')
dot.edge('uc8', 'uc18', label='<<include>>', style='dashed', color='#9C27B0')
dot.edge('uc5', 'uc19', label='<<extend>>', style='dashed', color='#9C27B0')
dot.edge('uc13', 'uc19', label='<<extend>>', style='dashed', color='#9C27B0')

# System actor connections
dot.edge('system', 'uc15', color='#9C27B0')
dot.edge('system', 'uc16', color='#9C27B0')
dot.edge('system', 'uc17', color='#9C27B0')
dot.edge('system', 'uc18', color='#9C27B0')
dot.edge('system', 'uc19', color='#9C27B0')

# Render
dot.render('UseCase_Diagram', format='png', cleanup=True)
print("Use Case Diagram created: UseCase_Diagram.png")
