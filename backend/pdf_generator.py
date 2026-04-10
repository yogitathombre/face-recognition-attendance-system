from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from datetime import datetime
import os

def generate_salary_slip_pdf(employee_data, salary_data, attendance_summary, month, year, output_path):
    """
    Generate salary slip PDF
    
    Args:
        employee_data: dict with name, employee_id, email
        salary_data: dict with salary breakdown
        attendance_summary: dict with attendance stats
        month: int (1-12)
        year: int
        output_path: str path to save PDF
    """
    doc = SimpleDocTemplate(output_path, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a237e'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#283593'),
        spaceAfter=12,
        spaceBefore=12
    )
    
    # Title
    title = Paragraph("SALARY SLIP", title_style)
    elements.append(title)
    elements.append(Spacer(1, 0.2*inch))
    
    # Month and Year
    month_names = ['', 'January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']
    period = Paragraph(f"<b>Period:</b> {month_names[month]} {year}", styles['Normal'])
    elements.append(period)
    elements.append(Spacer(1, 0.3*inch))
    
    # Employee Details
    emp_heading = Paragraph("Employee Details", heading_style)
    elements.append(emp_heading)
    
    emp_data = [
        ['Employee Name:', employee_data['name']],
        ['Employee ID:', employee_data['employee_id']],
        ['Email:', employee_data['email']],
        ['Generated On:', datetime.now().strftime('%d-%m-%Y %H:%M')]
    ]
    
    emp_table = Table(emp_data, colWidths=[2*inch, 4*inch])
    emp_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8eaf6')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    elements.append(emp_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Attendance Summary
    att_heading = Paragraph("Attendance Summary", heading_style)
    elements.append(att_heading)
    
    att_data = [
        ['Total Working Days', str(attendance_summary['total_working_days'])],
        ['Present Days', str(attendance_summary['present_days'])],
        ['Late Days', str(attendance_summary['late_days'])],
        ['Half Days', str(attendance_summary['half_days'])],
        ['Absent Days', str(attendance_summary['absent_days'])],
        ['Attendance %', f"{attendance_summary['attendance_percentage']}%"]
    ]
    
    att_table = Table(att_data, colWidths=[3*inch, 3*inch])
    att_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8eaf6')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    elements.append(att_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Salary Breakdown
    sal_heading = Paragraph("Salary Breakdown", heading_style)
    elements.append(sal_heading)
    
    sal_data = [
        ['Description', 'Amount (₹)'],
        ['Base Salary', f"₹ {salary_data['base_salary']:.2f}"],
        ['Per Day Salary', f"₹ {salary_data['per_day_salary']:.2f}"],
        ['Earned Salary', f"₹ {salary_data['earned_salary']:.2f}"],
        ['Late Penalty Deduction', f"- ₹ {salary_data['late_deduction']:.2f}"],
        ['Total Deductions', f"- ₹ {salary_data['total_deductions']:.2f}"],
        ['Incentives', f"+ ₹ {salary_data['incentives']:.2f}"],
    ]
    
    sal_table = Table(sal_data, colWidths=[3*inch, 3*inch])
    sal_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#283593')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige)
    ]))
    elements.append(sal_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Net Salary
    net_sal_data = [
        ['NET SALARY', f"₹ {salary_data['net_salary']:.2f}"]
    ]
    
    net_sal_table = Table(net_sal_data, colWidths=[3*inch, 3*inch])
    net_sal_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#4caf50')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.whitesmoke),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 14),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
    ]))
    elements.append(net_sal_table)
    elements.append(Spacer(1, 0.5*inch))
    
    # Footer
    footer = Paragraph(
        "<i>This is a computer-generated document. No signature is required.</i>",
        ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=colors.grey, alignment=TA_CENTER)
    )
    elements.append(footer)
    
    # Build PDF
    doc.build(elements)
    return output_path
