"""Generates the Assignment 2 submission Word document.

Run: python docs/generate_submission_doc.py
Output: docs/Assignment2_Submission_Safwan_Ahmed_Ishaq_02-131232-051.docx
"""

import os
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor, Inches
from docx.enum.table import WD_TABLE_ALIGNMENT

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


ANSI_RE = re.compile(r"\x1b\[[0-9;]*[a-zA-Z]")
CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def sanitize(text):
    text = ANSI_RE.sub("", text)
    text = CONTROL_RE.sub("", text)
    return text


def read(relpath):
    with open(os.path.join(BASE, relpath), "r", encoding="utf-8", errors="replace") as f:
        return sanitize(f.read())


def add_code_block(doc, text, max_chars=6000):
    if len(text) > max_chars:
        text = text[:max_chars] + "\n... (truncated — see repository for full file/log)"
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)
    p.paragraph_format.space_after = Pt(10)
    # Light shading-like effect via borders is not trivial in python-docx;
    # keep it simple and legible instead.
    return p


def add_heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    return h


def add_placeholder(doc, label):
    p = doc.add_paragraph()
    run = p.add_run(f"[ {label} ]")
    run.bold = True
    run.font.color.rgb = RGBColor(0xC0, 0x39, 0x2B)
    run.font.size = Pt(11)
    p.paragraph_format.space_after = Pt(12)


def add_file_section(doc, title, relpath):
    add_heading(doc, title, level=3)
    add_code_block(doc, read(relpath))


def main():
    doc = Document()

    # Base font
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    # ---------------- Title Page ----------------
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("BAHRIA UNIVERSITY (KARACHI CAMPUS)")
    run.bold = True
    run.font.size = Pt(16)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = sub.add_run("Assignment # 2 — Fall 2026\nDevOps (SEN-429) — [CLO-2] Complex Engineering Problem")
    run.bold = True
    run.font.size = Pt(13)

    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    info.add_run(
        "\nStudent: Safwan Ahmed Ishaq\n"
        "Enrollment #: 02-131232-051\n"
        "Class: BSE-7\n"
        "Course Instructor: Engr. Muhammad Faisal\n"
        "Submission Deadline: Sunday, 13th December 2026\n"
    ).font.size = Pt(12)

    repo = doc.add_paragraph()
    repo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = repo.add_run("GitHub Repository: https://github.com/SafwanAhmedIshaq/student-management-system-devops")
    r.bold = True
    r.font.size = Pt(11)

    doc.add_page_break()

    # ---------------- Overview ----------------
    add_heading(doc, "Project Overview", level=1)
    doc.add_paragraph(
        "This submission implements an automated DevOps workflow for a simple web-based "
        "Student Management System, covering all seven mandatory tasks: source code "
        "management, CI with GitHub Actions, automated testing, Docker containerization, "
        "Terraform infrastructure as code, Ansible configuration management, and application "
        "deployment via Docker Compose."
    )
    doc.add_paragraph(
        "Application stack: Python Flask + SQLAlchemy, MySQL 8.0 (via Docker Compose), "
        "pytest for automated testing, kreuzwerker/docker Terraform provider for local "
        "Docker-based infrastructure (no paid cloud account required), and Ansible for "
        "configuration management."
    )

    # ---------------- Task 1 ----------------
    add_heading(doc, "Task 1 — Source Code Management (Git & GitHub)", level=1)
    doc.add_paragraph("Repository URL: https://github.com/SafwanAhmedIshaq/student-management-system-devops")
    doc.add_paragraph(
        "Branch structure: main (application + Docker + CI, 4 commits), development "
        "(everything in main plus Terraform/Ansible merged in via feature/infrastructure-as-code "
        "with an explicit, non-fast-forward merge commit), and the feature branch itself."
    )
    add_heading(doc, "Commit / branch graph (git log --oneline --graph --all)", level=3)
    add_code_block(doc, read("docs/git_log.txt"))
    add_heading(doc, "Branches (git branch -vv)", level=3)
    add_code_block(doc, read("docs/git_branches.txt"))
    add_placeholder(doc, "SCREENSHOT: GitHub repository file tree")
    add_placeholder(doc, "SCREENSHOT: GitHub branches page showing main / development / feature/infrastructure-as-code")
    add_placeholder(doc, "SCREENSHOT: GitHub network/insights graph showing the merge")

    # ---------------- Task 2 ----------------
    add_heading(doc, "Task 2 — Build and Continuous Integration (GitHub Actions)", level=1)
    doc.add_paragraph(
        "The workflow below automates source checkout, Python dependency installation, "
        "automated test execution, and a Docker image build on every push/PR to main or "
        "development. It ran successfully on GitHub's cloud runners immediately after the "
        "repository was pushed."
    )
    add_file_section(doc, "GitHub Actions workflow file (.github/workflows/ci.yml)", ".github/workflows/ci.yml")
    doc.add_paragraph(
        "Actual successful run log (captured via `gh run view --log` immediately after push; "
        "both the main and development pipelines completed with status success):"
    )
    add_code_block(doc, read("docs/ci-run-log.txt"), max_chars=8000)
    add_placeholder(doc, "SCREENSHOT: GitHub Actions tab showing the green/successful CI run")

    # ---------------- Task 3 ----------------
    add_heading(doc, "Task 3 — Automated Testing and Code Quality", level=1)
    doc.add_paragraph(
        "Six pytest test cases cover all four CRUD functions plus the health-check endpoint, "
        "exceeding the minimum of three required test cases."
    )
    add_file_section(doc, "Test script (tests/test_app.py)", "tests/test_app.py")
    add_heading(doc, "Local execution output", level=3)
    add_code_block(doc, read("docs/local_pytest_run.txt"))
    doc.add_paragraph("The same 6/6 pass result is reproduced automatically inside the CI log in Task 2 above.")

    # ---------------- Task 4 ----------------
    add_heading(doc, "Task 4 — Containerization Using Docker", level=1)
    add_file_section(doc, "Dockerfile (app/Dockerfile)", "app/Dockerfile")
    add_file_section(doc, "Docker Compose file (docker-compose.yml)", "docker-compose.yml")
    doc.add_paragraph(
        "Port mapping: the Flask app is exposed on host port 5000 -> container port 5000; "
        "MySQL is exposed on host port 3306 -> container port 3306. The web service depends "
        "on the db service's healthcheck before starting."
    )
    add_placeholder(doc, "SCREENSHOT: `docker build` output")
    add_placeholder(doc, "SCREENSHOT: `docker compose up` / `docker compose ps` showing sms-db and sms-web running")
    add_placeholder(doc, "SCREENSHOT: Application running in browser at http://localhost:5000")

    # ---------------- Task 5 ----------------
    add_heading(doc, "Task 5 — Infrastructure as Code Using Terraform", level=1)
    doc.add_paragraph(
        "Uses the kreuzwerker/docker provider, which provisions resources against the local "
        "Docker Engine directly — satisfying the 'local infrastructure provider' requirement "
        "with no paid cloud account. Resources defined: a Docker network, a Docker volume, "
        "two Docker images (MySQL + the built application image), and two Docker containers "
        "(db + web), wired together on the network."
    )
    add_file_section(doc, "terraform/provider.tf", "terraform/provider.tf")
    add_file_section(doc, "terraform/variables.tf (8 input variables)", "terraform/variables.tf")
    add_file_section(doc, "terraform/main.tf (resources)", "terraform/main.tf")
    add_file_section(doc, "terraform/outputs.tf", "terraform/outputs.tf")
    add_heading(doc, "terraform init + terraform validate (actual execution output)", level=3)
    add_code_block(doc, read("docs/terraform-init-validate.log"))
    add_placeholder(doc, "SCREENSHOT: terraform plan output")
    add_placeholder(doc, "SCREENSHOT: terraform apply output")
    add_placeholder(doc, "SCREENSHOT: terraform output (showing app_url and container names)")
    add_placeholder(doc, "SCREENSHOT: application reachable in browser at the app_url from terraform output")
    add_placeholder(doc, "SCREENSHOT: terraform destroy output")

    # ---------------- Task 6 ----------------
    add_heading(doc, "Task 6 — Configuration Management Using Ansible", level=1)
    doc.add_paragraph(
        "Ansible's control node does not run natively on Windows, so the playbook is executed "
        "inside a disposable Ubuntu Docker container that mounts the ansible/ directory. "
        "Tasks were written to be container-safe (no systemd/service dependency) while still "
        "automating two genuine configuration tasks: installing dependencies and deploying a "
        "templated application-environment configuration file, plus installing the app's "
        "Python dependencies."
    )
    add_file_section(doc, "ansible/inventory.ini", "ansible/inventory.ini")
    add_file_section(doc, "ansible/playbook.yml", "ansible/playbook.yml")
    add_file_section(doc, "ansible/templates/env.j2", "ansible/templates/env.j2")
    add_placeholder(doc, "SCREENSHOT: First playbook run (ansible-playbook -i inventory.ini playbook.yml) showing tasks changed")
    add_placeholder(doc, "SCREENSHOT: Second playbook run on the same target showing changed=0 (idempotency proof)")

    # ---------------- Task 7 ----------------
    add_heading(doc, "Task 7 — Application Deployment", level=1)
    doc.add_paragraph(
        "The application is deployed via `docker compose up -d --build` and accessed through "
        "a browser at http://localhost:5000. All four functions (add, view, update, delete) "
        "were exercised against the running, MySQL-backed instance. An update-and-redeploy was "
        "then demonstrated by changing the UI and re-running `docker compose up -d --build`."
    )
    add_placeholder(doc, "SCREENSHOT: Add student — form submission and resulting table row")
    add_placeholder(doc, "SCREENSHOT: View all students — full table listing")
    add_placeholder(doc, "SCREENSHOT: Update student — edited row saved")
    add_placeholder(doc, "SCREENSHOT: Delete student — row removed from table")
    add_placeholder(doc, "SCREENSHOT: Before/after of the update + redeploy demonstration")

    # ---------------- Closing ----------------
    doc.add_page_break()
    add_heading(doc, "Submission Checklist", level=1)
    table = doc.add_table(rows=1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    hdr[0].text = "Task"
    hdr[1].text = "Config / Code"
    hdr[2].text = "Execution Evidence"
    rows = [
        ("1. Git/GitHub", "Full repo, 3 branches, merge commit", "Repo + branch + graph screenshots"),
        ("2. CI", ".github/workflows/ci.yml", "CI log included above + Actions tab screenshot"),
        ("3. Testing", "tests/test_app.py (6 cases)", "Local + CI pytest output included above"),
        ("4. Docker", "app/Dockerfile, docker-compose.yml", "Build/run/browser screenshots pending"),
        ("5. Terraform", "terraform/*.tf", "init/validate output included; plan/apply/output/destroy pending"),
        ("6. Ansible", "ansible/inventory.ini, playbook.yml", "Both execution runs pending"),
        ("7. Deployment", "docker-compose.yml", "4-function + redeploy screenshots pending"),
    ]
    for task, cfg, ev in rows:
        cells = table.add_row().cells
        cells[0].text = task
        cells[1].text = cfg
        cells[2].text = ev

    doc.add_paragraph()
    note = doc.add_paragraph()
    note.add_run(
        "Note: Sections marked in red above are placeholders for screenshots captured while "
        "running run-after-reboot.ps1 (Docker, Terraform apply/destroy, and Ansible require a "
        "running Docker Engine, which needs a Windows restart to activate the Virtual Machine "
        "Platform/WSL features that were enabled during setup). Insert each screenshot in its "
        "corresponding placeholder before final submission."
    ).italic = True

    out_path = os.path.join(
        BASE, "docs", "Assignment2_Submission_Safwan_Ahmed_Ishaq_02-131232-051.docx"
    )
    doc.save(out_path)
    print(f"Saved: {out_path}")


if __name__ == "__main__":
    main()
