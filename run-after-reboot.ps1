# Run this AFTER restarting Windows (Virtual Machine Platform / WSL were just
# enabled and need the reboot to activate). Open PowerShell in this project
# folder and run:  .\run-after-reboot.ps1
#
# It pauses at each task so you can take the required screenshot before
# moving to the next one. Press Enter at each prompt to continue.

$ErrorActionPreference = "Stop"
$docker = "C:\Program Files\Docker\Docker\resources\bin\docker.exe"
$terraform = (Get-Command terraform -ErrorAction SilentlyContinue).Source
if (-not $terraform) {
    $terraform = "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\Hashicorp.Terraform_Microsoft.Winget.Source_8wekyb3d8bbwe\terraform.exe"
}

Write-Host "`n=== Starting Docker Desktop ===" -ForegroundColor Cyan
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
Write-Host "Waiting for the Docker engine (can take 1-2 minutes on first boot)..."
do {
    Start-Sleep -Seconds 5
    & $docker info *> $null
} until ($LASTEXITCODE -eq 0)
Write-Host "Docker engine is ready." -ForegroundColor Green

# ---------------- TASK 4: Docker Compose ----------------
Write-Host "`n=== TASK 4: Docker + Docker Compose ===" -ForegroundColor Cyan
docker compose build
docker compose up -d
docker compose ps
Write-Host "Open http://localhost:5000 in your browser, add/update/delete a student, and screenshot it." -ForegroundColor Yellow
Read-Host "Press Enter once screenshotted to continue to Task 5 (Terraform)"

# ---------------- TASK 5: Terraform ----------------
Write-Host "`n=== TASK 5: Terraform ===" -ForegroundColor Cyan
Push-Location terraform
& $terraform init
& $terraform validate
& $terraform plan
& $terraform apply -auto-approve
& $terraform output
Write-Host "Visit the app_url printed above (e.g. http://localhost:5050) and screenshot it." -ForegroundColor Yellow
Read-Host "Press Enter once screenshotted to destroy the Terraform-managed infrastructure"
& $terraform destroy -auto-approve
Pop-Location

# ---------------- TASK 6: Ansible (via disposable Ubuntu container) ----------------
Write-Host "`n=== TASK 6: Ansible ===" -ForegroundColor Cyan
docker rm -f ansible-control *> $null
docker run -d --name ansible-control -v "${PWD}/ansible:/ansible" ubuntu:22.04 sleep infinity
docker exec ansible-control bash -c "apt-get update -qq && apt-get install -y -qq ansible python3-pip > /dev/null 2>&1"

Write-Host "`n--- First run (expect changed > 0) ---" -ForegroundColor Yellow
docker exec -w /ansible ansible-control ansible-playbook -i inventory.ini playbook.yml

Write-Host "`n--- Second run (expect changed=0, proving idempotency) ---" -ForegroundColor Yellow
docker exec -w /ansible ansible-control ansible-playbook -i inventory.ini playbook.yml

Write-Host "Screenshot BOTH runs above (scroll back for the first one)." -ForegroundColor Yellow
Read-Host "Press Enter once screenshotted to clean up the Ansible container"
docker rm -f ansible-control

Write-Host "`n=== TASK 7: Deployment is already live via docker compose ===" -ForegroundColor Cyan
Write-Host "Exercise add/view/update/delete at http://localhost:5000 and screenshot each."
Write-Host "To demonstrate an update+redeploy: edit app/templates/index.html, then run:"
Write-Host "  docker compose up -d --build"
Write-Host "`nWhen fully done, stop everything with: docker compose down -v"
