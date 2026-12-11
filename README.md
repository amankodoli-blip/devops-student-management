# End-to-End DevOps Mini Project

## Student Management System
Flask demo for Git/GitHub, Jenkins CI, pytest, Docker, deployment,
Prometheus and Grafana.

## Run on Windows PowerShell
```powershell
py -m venv .venv
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
$env:PYTHONPATH="app"
pytest -q
python app/app.py
```
Open http://localhost:5000

## Run with Docker Compose
```powershell
docker compose up --build -d
```
App: http://localhost:5000 | Prometheus: http://localhost:9090
| Grafana: http://localhost:3000 (admin / change-this-password)

In Grafana, add a Prometheus data source URL: http://prometheus:9090.
Use query `flask_http_request_total` in a dashboard panel.

Grafana is provisioned automatically with a Prometheus datasource and a
Student Management dashboard.

## GitHub
```powershell
git init
git add .
git commit -m "Initial DevOps mini project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/devops-student-management.git
git push -u origin main
```

## Jenkins
Create a Pipeline job, connect the GitHub repository, and set script path
to Jenkinsfile. The Jenkins agent needs Python, pip, Docker CLI and access
to the Docker daemon. This Jenkinsfile uses Linux `sh` steps. Use a Linux
agent (recommended) or convert them to Windows `bat` steps.

## AWS EC2
1. Launch an Ubuntu EC2 instance and restrict SSH (22) to your own IP.
2. Install Docker Engine and the Compose plugin using Docker's current
   official Ubuntu instructions.
3. SSH to EC2, clone this GitHub repository, and run:
   `docker compose up --build -d`
4. For a short classroom demo, allow TCP 5000 only from your IP.
5. Do not expose Grafana (3000) or Prometheus (9090) publicly. Use:
   `ssh -i YOUR-KEY.pem -L 3000:localhost:3000 -L 9090:localhost:9090 ubuntu@EC2-PUBLIC-IP`
   Then open localhost:3000 and localhost:9090 on your laptop.

## Important
Student records are in memory and reset on restart. Change the Grafana
password. AWS may incur charges; check current pricing and create a budget.
Stop/terminate resources after the demo. Production needs HTTPS, a database,
authentication, secrets management, backups and restricted network access.
