from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

def generate_discharge_report(filename, data_summary):
    """
    Generate a simple PDF report for water release history.
    """
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # Header
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, height - 50, "DAM OS - Water Release Report")
    c.setFont("Helvetica", 12)
    c.drawString(100, height - 70, f"Date: {data_summary.get('date', 'N/A')}")
    
    # Stats
    c.drawString(100, height - 120, f"Average Reservoir Level: {data_summary.get('avg_level', '0')} m")
    c.drawString(100, height - 140, f"Total Discharge Volume: {data_summary.get('total_vol', '0')} m³")
    
    # Table Placeholder
    c.drawString(100, height - 180, "Discharge Log Highlights:")
    y = height - 200
    for entry in data_summary.get('logs', []):
        c.drawString(120, y, entry)
        y -= 20
        
    c.save()
    return filename
