# Student Management System

DevOps Assignment 2 (Fall 2026) - Bahria University, Karachi Campus  
Course: DevOps (SEN-429) | Section: BSE-7 B | Instructor: Engr. Muhammad Faisal

**Student:** Ali Hassan Azad (02-131232-027)  
**Planned repository (not created until pushed):** https://github.com/alihassanazad8245/devops-assignment-2-student-management-system

A small web application to add, view, update and delete student records, together with a
complete DevOps workflow: Git branching, GitHub Actions CI, automated tests, Docker,
Docker Compose, Terraform, Ansible and a versioned deployment.

## Features
- Dashboard with totals and a department breakdown
- Student table with search and department filter
- Add / edit student forms with server-side validation
- Delete with a confirmation dialog
- `/health` endpoint used by Docker health checks

## Technology
Python 3.12, Flask 3.1, SQLite, Gunicorn, unittest, Docker, Docker Compose,
GitHub Actions, Terraform (Docker provider), Ansible.

## Project structure
```
app/                 Flask application (routes, db, validation, templates, static files)
tests/               Automated tests (unittest)
Dockerfile           Image definition
docker-compose.yml   Deployment definition
.github/workflows/   GitHub Actions pipeline (ci.yml)
terraform/           Infrastructure as Code (Docker network, volume, container)
ansible/             Inventory, playbook and template
docs/                Git commands and the v1.1.0 update patch
scripts/             Browser check used by the deployment workflow
run.py               Application entry point
```

## Run locally (Windows PowerShell)
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```
Open http://localhost:5000

## Run the tests
```powershell
python -m unittest discover -s tests -v
```

## Run with Docker Compose
```powershell
docker compose up -d --build
```
Open http://localhost:5000 - stop with `docker compose down` (data stays in the `student_data` volume).

## Terraform (local Docker provider)
```powershell
docker build -t student-management-system:1.0.0 .
cd terraform
terraform init
terraform validate
terraform plan
terraform apply
terraform output
terraform destroy
```
The Terraform container uses port 8080 so it does not clash with Compose on port 5000.

## Ansible (run inside WSL Ubuntu)
```bash
cd ansible
ansible-playbook -i inventory.ini playbook.yml --ask-become-pass
```

## No local installs needed
The workflow `.github/workflows/infrastructure.yml` runs Terraform, Ansible and the Docker Compose
deployment (with browser checks and the v1.1.0 update) on a free GitHub runner. Start it from
the Actions tab (Run workflow). Browser screenshots are saved as the `browser-screenshots` artifact.

See `docs/GIT_COMMANDS.md` for the complete Git and GitHub workflow.
