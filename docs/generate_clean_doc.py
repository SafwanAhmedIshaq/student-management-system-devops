"""Generates a short, clean Assignment 2 submission document (screenshots-first).

Run: python docs/generate_clean_doc.py
Output: docs/Assignment2_Submission_Clean.docx
"""

import os

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, Inches, RGBColor

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(BASE, "docs", "screenshots")
BLACK = RGBColor(0x00, 0x00, 0x00)


def heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = BLACK
    return h


def para(doc, text, bold=False, italic=False, size=11):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    run.font.color.rgb = BLACK
    return p


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    run = p.add_run(text)
    run.font.color.rgb = BLACK
    run.font.size = Pt(11)
    return p


def code(doc, text, size=9):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(size)
    run.font.color.rgb = BLACK
    p.paragraph_format.space_after = Pt(10)
    return p


def read_file(relpath):
    with open(os.path.join(BASE, relpath), "r", encoding="utf-8", errors="replace") as f:
        return f.read().rstrip("\n")


def code_file(doc, relpath, size=8.5):
    para(doc, relpath, bold=True, size=10)
    code(doc, read_file(relpath), size=size)


def picture(doc, filename, caption=None, width=6.3):
    if caption:
        cap = para(doc, caption, italic=True, size=9.5)
        cap.paragraph_format.space_after = Pt(4)
    pic_p = doc.add_paragraph()
    pic_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = pic_p.add_run()
    run.add_picture(os.path.join(SHOTS, filename), width=Inches(width))
    pic_p.paragraph_format.space_after = Pt(14)


def main():
    doc = Document()

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)
    style.font.color.rgb = BLACK

    # ---- Title ----
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("BAHRIA UNIVERSITY (KARACHI CAMPUS)")
    r.bold = True
    r.font.size = Pt(16)
    r.font.color.rgb = BLACK

    s = doc.add_paragraph()
    s.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = s.add_run("Assignment # 2 - Fall 2026\nDevOps (SEN-429)")
    r.bold = True
    r.font.size = Pt(13)
    r.font.color.rgb = BLACK

    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = info.add_run(
        "\nStudent: Safwan Ahmed Ishaq\n"
        "Enrollment #: 02-131232-051\n"
        "Class: BSE-7\n"
        "Course Instructor: Engr. Muhammad Faisal\n"
    )
    r.font.size = Pt(12)
    r.font.color.rgb = BLACK

    repo = doc.add_paragraph()
    repo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = repo.add_run("GitHub Repository:\nhttps://github.com/SafwanAhmedIshaq/student-management-system-devops")
    r.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = BLACK

    doc.add_page_break()

    # ---- Task 1 ----
    heading(doc, "Task 1: Source Code Management (Git & GitHub)")
    bullet(doc, "Repository created and application source code uploaded.")
    bullet(doc, "Branches: main, development, and feature/infrastructure-as-code.")
    bullet(doc, "4 commits on main; feature branch merged into development.")
    picture(doc, "gh_repo.png", "Repository file tree and commit history")
    picture(doc, "gh_branches.png", "Branches: main, development, feature/infrastructure-as-code")

    # ---- Task 2 ----
    heading(doc, "Task 2: Build and Continuous Integration (GitHub Actions)")
    para(doc, "Workflow file: .github/workflows/ci.yml")
    bullet(doc, "Automates source checkout, dependency install, test run, and Docker build.")
    bullet(doc, "Triggers on every push/PR to main and development.")
    code_file(doc, ".github/workflows/ci.yml")
    picture(doc, "gh_actions.png", "Successful CI pipeline runs (all green)")

    # ---- Task 3 ----
    heading(doc, "Task 3: Automated Testing and Code Quality")
    para(doc, "Test script: tests/test_app.py - 6 test cases covering add, view, update, delete, "
              "index page load, and health check.")
    code_file(doc, "tests/test_app.py")
    para(doc, "Execution output", bold=True, size=10.5)
    code(doc, "============================== 6 passed in 2.33s ===============================")

    # ---- Task 4 ----
    heading(doc, "Task 4: Containerization Using Docker")
    para(doc, "Files: app/Dockerfile, docker-compose.yml (web + MySQL database services, port "
              "mapping 5000:5000 and 3306:3306).")
    code_file(doc, "app/Dockerfile")
    code_file(doc, "docker-compose.yml")
    para(doc, "docker compose ps", bold=True, size=10.5)
    code(doc,
         "NAME      IMAGE           STATUS                    PORTS\n"
         "sms-db    mysql:8.0       Up (healthy)              0.0.0.0:3306->3306/tcp\n"
         "sms-web   devopsass-web   Up                        0.0.0.0:5000->5000/tcp"
         )
    picture(doc, "05_app_add_view.png", "Application running in browser - Add and View")

    # ---- Task 5 ----
    heading(doc, "Task 5: Infrastructure as Code Using Terraform")
    para(doc, "Files: terraform/main.tf, variables.tf, outputs.tf, provider.tf - uses the local "
              "Docker provider (kreuzwerker/docker), no paid cloud account required. Defines a "
              "Docker network, volume, two images, and two containers (app + database).")
    code_file(doc, "terraform/provider.tf")
    code_file(doc, "terraform/variables.tf")
    code_file(doc, "terraform/main.tf")
    code_file(doc, "terraform/outputs.tf")
    bullet(doc, "terraform init / validate - configuration valid, provider installed.")
    bullet(doc, "terraform plan - 6 resources to add.")
    bullet(doc, "terraform apply - Apply complete! Resources: 6 added, 0 changed, 0 destroyed.")
    code(doc,
         "Outputs:\n\n"
         "app_url = \"http://localhost:5050\"\n"
         "db_container_name = \"tf-sms-db\"\n"
         "network_name = \"sms-network\"\n"
         "web_container_name = \"tf-sms-web\""
         )
    picture(doc, "tf_app_browser.png", "Application reachable at the app_url output (localhost:5050)")
    bullet(doc, "terraform destroy - all provisioned resources removed.")

    # ---- Task 6 ----
    heading(doc, "Task 6: Configuration Management Using Ansible")
    para(doc, "Files: ansible/inventory.ini, ansible/playbook.yml. Automates: installing "
              "dependencies and deploying the application environment configuration file.")
    code_file(doc, "ansible/inventory.ini")
    code_file(doc, "ansible/playbook.yml")
    para(doc, "First run - ansible-playbook -i inventory.ini playbook.yml", bold=True, size=10.5)
    code(doc,
         "TASK [Install required system packages (dependencies)] changed: [localhost]\n"
         "TASK [Ensure application directory exists] changed: [localhost]\n"
         "TASK [Deploy application environment configuration file] changed: [localhost]\n"
         "TASK [Install Python dependencies for the app] changed: [localhost]\n\n"
         "PLAY RECAP\n"
         "localhost : ok=5  changed=4  unreachable=0  failed=0"
         )
    para(doc, "Second run on the same target (idempotency check)", bold=True, size=10.5)
    code(doc,
         "TASK [Install required system packages (dependencies)] ok: [localhost]\n"
         "TASK [Ensure application directory exists] ok: [localhost]\n"
         "TASK [Deploy application environment configuration file] ok: [localhost]\n"
         "TASK [Install Python dependencies for the app] ok: [localhost]\n\n"
         "PLAY RECAP\n"
         "localhost : ok=5  changed=0  unreachable=0  failed=0"
         )
    para(doc, "changed=0 on the second run confirms the playbook is idempotent.", italic=True, size=10)

    # ---- Task 7 ----
    heading(doc, "Task 7: Application Deployment")
    para(doc, "Deployed using docker compose; accessed at http://localhost:5000. All four "
              "functions verified, followed by an update and redeploy.")
    picture(doc, "06_app_update.png", "Update function")
    picture(doc, "07_app_delete.png", "Delete function")
    picture(doc, "10_redeploy.png", "Update + redeploy - heading changed and redeployed, data persisted")

    out_path = os.path.join(BASE, "docs", "Assignment2_Submission_Clean_v4.docx")
    doc.save(out_path)
    print(f"Saved: {out_path}")


if __name__ == "__main__":
    main()
