# Student Management System — DevOps Assignment #2

**Student:** Safwan Ahmed Ishaq (02-131232-051)
**Course:** DevOps (SEN-429), Bahria University Karachi — Fall 2026

A simple web-based Student Management System (add / view / update / delete students)
built with Flask + MySQL, wired up with a full DevOps toolchain: Git/GitHub,
GitHub Actions CI, Docker/Docker Compose, Terraform, and Ansible.

Everything below is already built and committed to this repository. What's
left is the hands-on part only you can do on your own machine/account:
installing the tools, pushing to GitHub, running the pipeline, and taking the
required screenshots. Follow the tasks in order — each one maps directly to
a task in the assignment PDF.

> **If Docker Desktop was just installed and Windows asked to enable
> Virtual Machine Platform / WSL:** restart Windows first, then open
> PowerShell in this folder and run `.\run-after-reboot.ps1` — it drives
> Tasks 4, 5, and 6 end-to-end (Docker Compose, Terraform's full lifecycle,
> and Ansible via a container) and pauses at each step so you can screenshot
> before continuing.

---

## 0. Repository layout

```
app/                    Flask application (models, routes, templates, Dockerfile)
tests/                  pytest test suite (6 tests, all passing)
.github/workflows/ci.yml  GitHub Actions CI pipeline
docker-compose.yml      App + MySQL multi-container deployment
terraform/              IaC: provisions app+db as Docker resources locally
ansible/                Inventory + playbook: configuration management
```

**Branches already created locally:**
- `main` — app, Dockerfile, docker-compose.yml, CI workflow (3 commits)
- `development` — everything in `main`, plus Terraform/Ansible merged in via
  a feature branch (`feature/infrastructure-as-code`), with a real merge
  commit (not a fast-forward) so the history is visible in `git log --graph`.

Work from `development` locally day-to-day since it has the full project.

---

## 1. Task 1 — Source Code Management (Git & GitHub)

**What's already done:** repo initialized, 3+ meaningful commits, `main` +
`development` branches, a `feature/infrastructure-as-code` branch merged into
`development`.

**What you need to do:**

1. Create a new **empty** repository on GitHub (no README/.gitignore/license
   — ours already exist), e.g. `student-management-system-devops`.
2. Push all branches:
   ```powershell
   git remote add origin https://github.com/<your-username>/<your-repo>.git
   git push -u origin main
   git push -u origin development
   git push -u origin feature/infrastructure-as-code
   ```
3. Take screenshots of:
   - The GitHub repo page showing the file tree.
   - The branches page (`Insances/branches`) showing `main`, `development`,
     `feature/infrastructure-as-code`.
   - The commit history (`git log --oneline --graph --all` in your terminal,
     and/or the GitHub "Insights → Network" graph showing the merge).

**Submission:** Repository URL + the screenshots above.

---

## 2. Task 2 & 3 — CI, Automated Testing (GitHub Actions)

The workflow at [.github/workflows/ci.yml](.github/workflows/ci.yml) runs on
every push/PR to `main` or `development`:
1. Checks out the source code.
2. Installs Python + dependencies from `app/requirements.txt`.
3. Runs the pytest suite ([tests/test_app.py](tests/test_app.py) — 6 test
   cases covering index page load, add, view-all, update, delete, and the
   health endpoint).
4. Builds the Docker image.

**What you need to do:**

1. Once pushed to GitHub, go to the **Actions** tab — the workflow should
   trigger automatically and go green.
2. Screenshot the successful run (green checkmarks on each step).
3. Optionally run tests locally first to confirm before pushing:
   ```powershell
   pip install -r app/requirements.txt
   pip install pytest
   pytest tests/ -v
   ```
   (Already verified locally — all 6 tests pass.) Screenshot this terminal
   output too.

**Submission:** `ci.yml` (already in repo) + pipeline screenshot + test
execution screenshot.

---

## 3. Task 4 — Containerization (Docker)

Install **Docker Desktop** for Windows first (enable the WSL2 backend when
prompted): https://www.docker.com/products/docker-desktop/

Files: [app/Dockerfile](app/Dockerfile), [docker-compose.yml](docker-compose.yml)

```powershell
# Build and run with plain Docker (app only, SQLite fallback)
docker build -t student-management-system ./app
docker run -d -p 5000:5000 --name sms-standalone student-management-system

# Or bring up the full stack (app + MySQL) with Compose — recommended
docker compose up -d --build
docker compose ps
```

Open http://localhost:5000 in a browser. Port mapping is `5000:5000` (host:container).

**What you need to do / screenshot:**
- `docker build` output (image built successfully).
- `docker compose up` output showing both `sms-db` and `sms-web` healthy/running.
- `docker ps` / `docker compose ps` showing both containers up.
- The app running in a browser at `http://localhost:5000`.

To stop: `docker compose down` (add `-v` to also wipe the DB volume).

**Submission:** Dockerfile, docker-compose.yml (already in repo) + screenshots above.

---

## 4. Task 5 — Infrastructure as Code (Terraform)

Install Terraform for Windows: https://developer.hashicorp.com/terraform/install
(easiest via `choco install terraform` if you have Chocolatey, or download the
zip and add it to your PATH).

This uses the **`kreuzwerker/docker`** provider — it talks to your local
Docker Engine, so no cloud account or billing is involved, satisfying the
"local infrastructure provider" requirement.

Resources defined in [terraform/main.tf](terraform/main.tf):
`docker_network`, `docker_volume`, `docker_image` (x2), `docker_container` (x2)
— the app and MySQL database, networked together, each independently
provisioned from the app's actual image.

Variables: [terraform/variables.tf](terraform/variables.tf) (8 input variables
— image names, ports, credentials, etc.)
Outputs: [terraform/outputs.tf](terraform/outputs.tf) (`app_url`, container
names, network name).

```powershell
cd terraform
terraform init
terraform validate
terraform plan
terraform apply          # type 'yes' when prompted
terraform output
# visit the URL shown by the app_url output, e.g. http://localhost:5050
terraform destroy        # type 'yes' when prompted
```

> Note: Terraform uses ports `5050`/`3307` (not `5000`/`3306`) so it won't
> collide if `docker compose` is also running. Stop one before running the
> other if you want to use the default ports, or just use the Terraform ones.

**What you need to do / screenshot:** the output of each of the six commands
above (`init`, `validate`, `plan`, `apply`, `output`, `destroy`), plus the app
reachable in a browser at the `app_url` output while it's up.

**Submission:** `terraform/` files (already in repo) + command-execution screenshots.

---

## 5. Task 6 — Configuration Management (Ansible)

Ansible's control node doesn't run natively on Windows. Since this machine
has Docker but no WSL Linux distro, the simplest path is to run Ansible
**inside a disposable Ubuntu container** that mounts the `ansible/` folder —
no WSL install needed. This is exactly what [run-after-reboot.ps1](run-after-reboot.ps1)
automates for you (Task 6 section), or do it manually:

```powershell
docker run -d --name ansible-control -v "${PWD}/ansible:/ansible" ubuntu:22.04 sleep infinity
docker exec ansible-control bash -c "apt-get update -qq && apt-get install -y -qq ansible python3-pip"

# First run - expect changed > 0
docker exec -w /ansible ansible-control ansible-playbook -i inventory.ini playbook.yml

# Second run - expect changed=0, proving idempotency
docker exec -w /ansible ansible-control ansible-playbook -i inventory.ini playbook.yml

docker rm -f ansible-control
```

(If you'd rather use real WSL: `wsl --install -d Ubuntu`, reboot, then inside
Ubuntu: `sudo apt update && sudo apt install -y ansible` and run
`ansible-playbook -i inventory.ini playbook.yml` from the mounted `/mnt/c/...` path.)

[ansible/inventory.ini](ansible/inventory.ini) targets `localhost`.
[ansible/playbook.yml](ansible/playbook.yml) automates:
1. Installing dependencies (`python3-pip`, `git`, `curl`).
2. Creating the app directory and deploying a templated `.env` config file
   (configuring the application environment).
3. Installing the app's Python dependencies (Flask, Flask-SQLAlchemy, PyMySQL)
   via the `pip` module.

**Demonstrate idempotency:** run the exact same command a second time. The
recap at the bottom should show `changed=0` (or very low) for most/all tasks,
proving nothing changed because the system was already in the desired state.
Screenshot both runs side by side (first run with `changed=` counts, second
run with `changed=0`).

**Submission:** `inventory.ini`, `playbook.yml` (already in repo) + both
execution outputs (first run + idempotent second run).

---

## 6. Task 7 — Application Deployment

1. Deploy via Compose: `docker compose up -d --build`.
2. Open `http://localhost:5000` in a browser.
3. Exercise all four functions and screenshot each:
   - **Add** a student via the form.
   - **View** the table listing all students.
   - **Update** a student's details inline and submit.
   - **Delete** a student and confirm it disappears from the table.
4. **Demonstrate an update + redeploy:** make a small visible change (e.g.
   edit the `<h1>` heading text or a button label in
   [app/templates/index.html](app/templates/index.html)), then:
   ```powershell
   git add app/templates/index.html
   git commit -m "Update UI heading text"
   docker compose up -d --build
   ```
   Refresh the browser and screenshot the updated page, showing the new
   version is live.

**Submission:** running application screenshots (all 4 functions + the
before/after update) + `docker-compose.yml` (already in repo).

---

## Quick local smoke test (no Docker needed)

To sanity-check the app without any containers, using plain Python + SQLite:

```powershell
cd app
pip install -r requirements.txt
$env:DATABASE_URL = "sqlite:///students.db"
python app.py
# visit http://localhost:5000
```

## Submission checklist

| Task | Files in repo | Your action needed |
|---|---|---|
| 1. Git/GitHub | full repo, 3 branches | push to GitHub, screenshot tree/branches/graph |
| 2. CI | `.github/workflows/ci.yml` | push, screenshot green Actions run |
| 3. Testing | `tests/test_app.py` | screenshot local `pytest` run |
| 4. Docker | `app/Dockerfile`, `docker-compose.yml` | build/run, screenshot containers + browser |
| 5. Terraform | `terraform/*.tf` | run the 6 commands, screenshot each |
| 6. Ansible | `ansible/inventory.ini`, `ansible/playbook.yml` | run twice via WSL, screenshot both |
| 7. Deployment | `docker-compose.yml` | screenshot all 4 functions + update/redeploy |
