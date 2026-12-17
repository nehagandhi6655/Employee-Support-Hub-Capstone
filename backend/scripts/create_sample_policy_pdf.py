import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

output = Path(__file__).resolve().parents[2] / "data" / "sample_policies" / "sample_leave_policy.pdf"
output.parent.mkdir(parents=True, exist_ok=True)

doc = SimpleDocTemplate(
    str(output),
    pagesize=A4,
    rightMargin=22 * mm,
    leftMargin=22 * mm,
    topMargin=20 * mm,
    bottomMargin=20 * mm,
)

styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    "PolicyTitle",
    parent=styles["Title"],
    alignment=TA_CENTER,
    textColor=colors.HexColor("#38245c"),
    fontSize=20,
    spaceAfter=8,
)

notice_style = ParagraphStyle(
    "Notice",
    parent=styles["Normal"],
    alignment=TA_CENTER,
    textColor=colors.HexColor("#a34b32"),
    fontSize=9,
    spaceAfter=20,
)

heading_style = ParagraphStyle(
    "SectionHeading",
    parent=styles["Heading2"],
    textColor=colors.HexColor("#38245c"),
    fontSize=12,
    spaceBefore=12,
    spaceAfter=5,
)

body_style = ParagraphStyle(
    "PolicyBody",
    parent=styles["BodyText"],
    fontSize=10,
    leading=15,
    spaceAfter=8,
)

sections = [
    ("1. Leave types and balance",
     "Every employee gets 12 days of casual leave (CL) and 8 days of sick leave (SL) per calendar year. Leave is credited on 1 January."),
    ("2. Applying for leave",
     "Apply for leave in the HR portal. Casual leave must be applied for at least 2 working days in advance. Sick leave can be applied on the same day, or within 2 working days after returning to work."),
    ("3. Half-day leave",
     "Half-day leave is allowed for both casual leave and sick leave."),
    ("4. Approval",
     "The reporting manager approves or rejects a leave request within 2 working days. If the manager is on leave, the request goes to the backup approver named in the HR portal."),
    ("5. Balance limit and loss of pay",
     "An employee cannot apply for more days than their available balance. Extra days are loss of pay (LOP), and only with HR approval."),
    ("6. Cancelling leave",
     "Approved leave can be cancelled by the employee before the leave start date. The manager is notified by email."),
    ("7. Carry-over of unused leave",
     "Up to 5 days of unused casual leave can be carried over to the next year. Carried-over days must be used by 31 March, or they lapse. Sick leave cannot be carried over."),
    ("8. Leave during probation",
     "During the first 3 months (probation), employees can take sick leave only. Casual leave can be used from the fourth month."),
    ("9. Leave during the notice period",
     "Casual leave during the notice period needs HR approval. Unused casual leave is not paid out when an employee leaves."),
    ("10. Company holidays",
     "There are 10 company holidays each year. The list is published in the HR portal every December. A company holiday that falls inside a leave period is not counted as leave."),
]

story = [
    Paragraph("SAMPLE LEAVE POLICY", title_style),
    Paragraph("Made up, for training only", notice_style),
]

for heading, content in sections:
    story.append(Paragraph(heading, heading_style))
    story.append(Paragraph(content, body_style))

story.append(Spacer(1, 12))
story.append(Paragraph(
    "Training document only - not an actual company policy.",
    notice_style,
))

doc.build(story)

print("PDF created successfully.")
print("File:", output)
print("Sections:", len(sections))
print("File exists:", output.exists())

