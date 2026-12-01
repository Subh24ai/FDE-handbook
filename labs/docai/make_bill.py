from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
ITEMS = [("Room charges (4 days x 3,000)", "12,000.00"), ("Surgeon fees", "25,000.00"), ("Anaesthesia", "6,500.00"),
         ("Medicines and consumables", "3,980.50"), ("Investigations (CBC, USG abdomen)", "770.00")]
TOTAL = "48,250.50"
st = getSampleStyleSheet()
doc = SimpleDocTemplate("bill.pdf", pagesize=A4)
flow = [Paragraph("CITY CARE MULTISPECIALITY HOSPITAL, PUNE", st["Title"]),
        Paragraph("Final Bill (Inpatient)", st["Heading2"]),
        Paragraph("Patient: Rahul Patil &nbsp;&nbsp; Policy No: SM-104233 &nbsp;&nbsp; Bill No: CC/IP/2027/0412", st["Normal"]),
        Paragraph("Admission: 2027-01-02 &nbsp;&nbsp; Discharge: 2027-01-06 &nbsp;&nbsp; Diagnosis: Acute appendicitis (K35.8)", st["Normal"]),
        Spacer(1, 12)]
t = Table([("Description", "Amount (INR)")] + ITEMS + [("TOTAL", TOTAL)], colWidths=[330, 120])
t.setStyle(TableStyle([("GRID", (0,0), (-1,-1), 0.5, colors.grey), ("ALIGN", (1,0), (1,-1), "RIGHT"),
                       ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"), ("FONTNAME", (0,-1), (-1,-1), "Helvetica-Bold")]))
flow += [t, Spacer(1, 12), Paragraph("This is a computer generated bill. Payment received: 48,250.50 by UPI.", st["Normal"])]
doc.build(flow)
GROUND = {"patient": "Rahul Patil", "policy": "SM-104233", "diagnosis_code": "K35.8", "total": "48,250.50",
          "items": ITEMS}
import json; json.dump(GROUND, open("ground.json", "w"))
print("bill.pdf written")
