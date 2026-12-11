from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt
from pptx import Presentation
from pptx.util import Inches as PptInches, Pt as PptPt
from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)


def make_diagram_images():
    architecture = Image.new("RGB", (1100, 520), "#f7f9fc")
    draw = ImageDraw.Draw(architecture)
    boxes = [
        (40, 210, 190, 310, "Developer\nGit / VS Code"),
        (260, 210, 410, 310, "GitHub\nSource Control"),
        (480, 210, 630, 310, "Jenkins\nTest + Build"),
        (700, 210, 850, 310, "Docker\nContainer"),
        (920, 210, 1070, 310, "AWS EC2\nDeployment"),
        (700, 390, 850, 470, "Prometheus\nMetrics"),
        (920, 390, 1070, 470, "Grafana\nDashboard"),
    ]
    for index, (x1, y1, x2, y2, label) in enumerate(boxes):
        border = "#15966b" if index >= 5 else "#3d67f1"
        draw.rounded_rectangle((x1, y1, x2, y2), radius=12, fill="white", outline=border, width=3)
        lines = label.split("\n")
        for line_index, line in enumerate(lines):
            bbox = draw.textbbox((0, 0), line)
            width = bbox[2] - bbox[0]
            draw.text((x1 + (x2 - x1 - width) / 2, y1 + 28 + line_index * 28), line, fill="#172033")
    for x1, x2 in [(190, 260), (410, 480), (630, 700), (850, 920)]:
        draw.line((x1, 260, x2, 260), fill="#738097", width=4)
        draw.polygon((x2 - 10, 252, x2, 260, x2 - 10, 268), fill="#738097")
    draw.line((775, 310, 775, 390), fill="#738097", width=4)
    draw.line((850, 430, 920, 430), fill="#738097", width=4)
    architecture.save(DOCS / "architecture.png")

    workflow = Image.new("RGB", (1100, 240), "#f7f9fc")
    draw = ImageDraw.Draw(workflow)
    labels = [
        ("1. Checkout", "Git / GitHub"),
        ("2. Install", "Python deps"),
        ("3. Test", "Pytest"),
        ("4. Build", "Docker image"),
        ("5. Deploy", "EC2 / Local"),
        ("6. Monitor", "Prometheus"),
    ]
    for index, (heading, detail) in enumerate(labels):
        x1 = 20 + index * 170
        x2 = x1 + 140
        draw.rounded_rectangle((x1, 70, x2, 170), radius=12, fill="white", outline="#3d67f1", width=3)
        for text, y in [(heading, 105), (detail, 138)]:
            bbox = draw.textbbox((0, 0), text)
            width = bbox[2] - bbox[0]
            draw.text((x1 + (140 - width) / 2, y), text, fill="#172033")
        if index < 5:
            draw.line((x2, 120, x1 + 170, 120), fill="#738097", width=4)
            draw.polygon((x1 + 160, 112, x1 + 170, 120, x1 + 160, 128), fill="#738097")
    workflow.save(DOCS / "cicd-workflow.png")


make_diagram_images()


def add_report_heading(document, text, level=1):
    paragraph = document.add_heading(text, level=level)
    paragraph.runs[0].font.name = "Aptos"
    return paragraph


document = Document()
section = document.sections[0]
section.top_margin = Inches(0.7)
section.bottom_margin = Inches(0.7)

title = document.add_heading("Design and Implementation of an End-to-End DevOps CI/CD Pipeline", 0)
title.alignment = 1
document.add_paragraph("Student Management System").alignment = 1
document.add_paragraph("College Mini Project Report").alignment = 1
document.add_paragraph("Technology Stack: Git, GitHub, Jenkins, Python Flask, Pytest, Docker, AWS EC2, Prometheus and Grafana").alignment = 1

add_report_heading(document, "1. Abstract")
document.add_paragraph(
    "This project implements a complete DevOps workflow for a responsive Student Management System. "
    "The application supports CRUD operations, search, health monitoring and Prometheus metrics. "
    "Git and Jenkins automate testing and delivery, Docker provides a portable runtime, AWS EC2 supports cloud deployment, "
    "and Prometheus and Grafana provide observability."
)

add_report_heading(document, "2. Objectives")
for item in [
    "Develop a Flask application with SQLite persistence.",
    "Implement add, view, edit, delete and search operations.",
    "Automate tests with Pytest.",
    "Build a Jenkins CI/CD pipeline.",
    "Containerize the application with Docker and Docker Compose.",
    "Deploy locally and prepare AWS EC2 deployment.",
    "Monitor the service with Prometheus and Grafana.",
]:
    document.add_paragraph(item, style="List Bullet")

add_report_heading(document, "3. System Architecture")
document.add_picture(str(DOCS / "architecture.png"), width=Inches(6.8))
document.add_paragraph(
    "Source code moves from the developer workstation through GitHub and Jenkins. "
    "Jenkins runs tests, creates the Docker image and deploys the application. "
    "Prometheus scrapes Flask metrics and Grafana visualizes them."
)

add_report_heading(document, "4. CI/CD Workflow")
document.add_picture(str(DOCS / "cicd-workflow.png"), width=Inches(6.8))

add_report_heading(document, "5. Application Components")
components = [
    ("Backend", "Python Flask with SQLite"),
    ("Frontend", "HTML5, CSS3 and JavaScript"),
    ("Testing", "Pytest API and metrics tests"),
    ("CI/CD", "Jenkins declarative pipeline"),
    ("Container", "Docker and Docker Compose"),
    ("Monitoring", "Prometheus and Grafana"),
]
table = document.add_table(rows=1, cols=2)
table.style = "Table Grid"
table.rows[0].cells[0].text = "Component"
table.rows[0].cells[1].text = "Technology"
for left, right in components:
    row = table.add_row().cells
    row[0].text = left
    row[1].text = right

add_report_heading(document, "6. API and Functional Testing")
for item in [
    "GET /health verifies database connectivity.",
    "GET /students lists all records or filtered search results.",
    "POST /students creates a record.",
    "PUT /students/<id>/edit updates a record.",
    "DELETE /students/<id>/delete removes a record.",
    "GET /metrics exposes Prometheus metrics.",
]:
    document.add_paragraph(item, style="List Bullet")

add_report_heading(document, "7. Jenkins Pipeline")
document.add_paragraph(
    "The pipeline has Checkout, Install dependencies, Automated tests, Application smoke test, "
    "Build Docker image and Deploy locally stages. JUnit test results are published and deployment "
    "is gated to the main branch."
)

add_report_heading(document, "8. Docker Deployment")
document.add_paragraph(
    "Docker Compose runs the web application, Prometheus and Grafana. "
    "A named volume persists SQLite data. Health checks ensure that the application is ready "
    "before it is considered healthy."
)

add_report_heading(document, "9. AWS EC2 Deployment Guide")
for item in [
    "Launch an Ubuntu EC2 instance and restrict SSH to your IP.",
    "Install Docker Engine and the Docker Compose plugin.",
    "Clone the GitHub repository onto the instance.",
    "Run docker compose up --build -d.",
    "Open TCP 5000 only from a restricted demonstration IP.",
    "Do not expose Grafana or Prometheus publicly; use SSH port forwarding for them.",
    "Stop or terminate resources after the demonstration and monitor account costs.",
]:
    document.add_paragraph(item, style="List Number")

add_report_heading(document, "10. Screenshots Checklist")
for item in [
    "Flask dashboard - desktop view",
    "Add student dialog",
    "Student search result",
    "Pytest terminal output",
    "Jenkins pipeline stage view",
    "Docker Compose containers",
    "Health endpoint response",
    "Prometheus target and metrics",
    "Grafana dashboard",
    "AWS EC2 deployment and application browser page",
]:
    document.add_paragraph("[ ] " + item)

add_report_heading(document, "11. Conclusion")
document.add_paragraph(
    "The project demonstrates an end-to-end DevOps lifecycle using source control, automation, containerization, "
    "cloud deployment and observability. The implementation is suitable for a college mini-project demonstration "
    "and can be extended with HTTPS, authentication, CI secrets, cloud databases and Kubernetes."
)

document.save(DOCS / "DevOps_Mini_Project_Report.docx")


presentation = Presentation()
presentation.slide_width = PptInches(13.333)
presentation.slide_height = PptInches(7.5)

slides = [
    ("End-to-End DevOps CI/CD Pipeline", "Student Management System\nGit | Jenkins | Docker | AWS | Monitoring"),
    ("Project Objectives", "CRUD student management\nAutomated testing\nContinuous deployment\nCloud deployment\nPrometheus and Grafana monitoring"),
    ("Application Architecture", "Flask + SQLite\nResponsive HTML/CSS/JavaScript\nREST endpoints and health API\nPrometheus metrics"),
    ("CI/CD Pipeline", "GitHub push\nJenkins checkout\nPytest automation\nDocker image build\nContainer deployment"),
    ("Docker and Deployment", "Docker Compose services\nPersistent SQLite volume\nApplication health check\nLocal and EC2 deployment"),
    ("Monitoring", "Prometheus scrapes /metrics\nGrafana provisioned datasource\nApplication request and latency panels"),
    ("Testing and Verification", "7 Pytest cases\nHealth endpoint\nCRUD operations\nValidation and search\nMetrics endpoint"),
    ("Demonstration Plan", "Show dashboard\nAdd/edit/delete/search\nRun tests\nShow Jenkins stages\nShow Docker containers\nShow Prometheus and Grafana\nShow AWS EC2 deployment"),
]

for index, (heading, body) in enumerate(slides):
    slide = presentation.slides.add_slide(presentation.slide_layouts[0])
    slide.shapes.title.text = heading
    slide.placeholders[1].text = body
    for shape in slide.shapes:
        if hasattr(shape, "text_frame") and shape.text_frame:
            for paragraph in shape.text_frame.paragraphs:
                paragraph.font.name = "Aptos"
                paragraph.font.size = PptPt(24 if shape is slide.shapes.title else 20)

presentation.save(DOCS / "DevOps_Mini_Project_Presentation.pptx")

print("Generated report and presentation in docs/")
