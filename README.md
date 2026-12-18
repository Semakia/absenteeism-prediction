# Employee Absence Prediction

![Angular](https://img.shields.io/badge/Angular-19-DD0031?logo=angular&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.6-009688?logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.5.2-F7931E?logo=scikitlearn&logoColor=white)
![Docker Compose](https://img.shields.io/badge/Docker%20Compose-Containerized-2496ED?logo=docker&logoColor=white)

---

## 📌 Overview

This project aims to develop a model for predicting employee absences within a company using machine learning techniques. The goal is to provide human resources managers with a predictive tool to anticipate and manage employee absences, thereby enabling better workforce planning and resource optimization.

## Description
The project is divided into several key stages:

- ### Data Collection:
Data regarding employee absences—including reasons, durations, and other relevant factors—is collected from the company's internal sources.

- ### Data Preprocessing:
The data is cleaned, transformed, and prepared for analysis.

- ### Modeling:
A predictive model is developed using machine learning techniques such as logistic regression. The model is trained on historical data to learn patterns and relationships.

- ### Model Evaluation:
The model's performance is evaluated using metrics such as accuracy and precision. This helps determine the model's effectiveness in predicting absences.

- ### Deployment and Use:
Once validated, the model can be deployed in the company's production environment. Human Resources managers can then use it to predict employee absences and make informed decisions regarding workforce planning.

## Application screenshots

These screenshots show the main pages of the application. The dashboard reflects
the model and data available in the local instance at capture time, so its
metrics may differ from a newly trained model. The prediction form contains
example inputs; no prediction was submitted.

### Login

The login page is the entry point for authenticated users.

![Login page](assets/screenshots/login.png)

### Dashboard

The dashboard summarizes absence statistics and the active model's performance.

![Dashboard page](assets/screenshots/dashboard_page.png)

### Employees

The employees page provides a searchable overview of employee records.

![Employees page](assets/screenshots/employees.png)

### Predictions

The predictions page lets users choose an employee or enter characteristics manually.

![Predictions page with manual entry selected](assets/screenshots/predictions_page.png)

### Guide

The guide explains absence reason groups and how to interpret prediction results.

![Guide page](assets/tutoriel/guide.png)

## Repository Contents

## Training procedure and evaluation

The supplied dataset (`src/backend/data/absenteeism_raw.csv`) contains 700
absence records. The target is an absence longer than the dataset median:
with this dataset, an event is labelled excessive when its duration is
**strictly greater than 3 hours**. The model estimates excessive absenteeism
for an absence event; it does not predict whether an employee will be absent
on a future date.

### Train or retrain a model

Start the application from the project root:

```bash
docker compose up --build
```

On a fresh database, the backend startup seed imports the bundled CSV and
trains the initial model automatically. To import a new or updated CSV into an
existing database and retrain:

1. Authenticate with `POST http://localhost:8001/api/v1/auth/login` using
   form fields `username` and `password`; take `access_token` from the response.
2. Upload the dataset:

   ```bash
   curl -X POST http://localhost:8001/api/v1/data/import-csv \
     -H "Authorization: Bearer <ACCESS_TOKEN>" \
     -F "file=@src/backend/data/absenteeism_raw.csv"
   ```

   The import is idempotent: already-imported rows are skipped.
3. Train and activate the selected model:

   ```bash
   curl -X POST http://localhost:8001/api/v1/data/train \
     -H "Authorization: Bearer <ACCESS_TOKEN>"
   ```

The training endpoint returns held-out metrics and the cross-validation
comparison. The same results are stored with the model version, exposed by
`GET /api/v1/data/model-versions`, and shown for the active model on the
dashboard. Model artifacts are stored in the `ml_artifacts` Docker volume.

### Model selection

Training uses a stratified 80/20 train/test split (`random_state=20`, 560
training rows and 140 test rows for this dataset). Model selection runs only on
the training partition with stratified cross-validation, using up to five
folds (five for this dataset). `StandardScaler` is fitted independently inside
each fold. The candidates are Logistic Regression (`max_iter=1000`) and Random
Forest (300 trees, `min_samples_leaf=2`, balanced class weights); the model
with the highest mean cross-validated ROC-AUC is selected, refitted on the full
training partition, and evaluated once on the untouched test partition.

The following results were measured on the supplied 700-row CSV. Cross-
validation values are **mean ± standard deviation** across the five folds:

| Candidate | Accuracy | Precision | Recall | F1 | ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
| Logistic Regression | 0.7304 ± 0.0285 | 0.7236 ± 0.0235 | 0.6627 ± 0.1003 | 0.6875 ± 0.0522 | 0.7789 ± 0.0219 |
| Random Forest | 0.7268 ± 0.0342 | 0.7037 ± 0.0449 | 0.6980 ± 0.0627 | 0.6987 ± 0.0386 | 0.8063 ± 0.0235 |

Random Forest was selected by mean ROC-AUC. On the separate 140-row test
partition, its metrics were:

| Accuracy | Precision | Recall | F1 | ROC-AUC |
| ---: | ---: | ---: | ---: | ---: |
| 0.7643 | 0.7123 | 0.8125 | 0.7591 | 0.8323 |

These are evaluation results for one reproducible random split, not a
production-performance guarantee. The cross-validation standard deviations
show the variation between folds; further validation on representative,
time-separated company data is needed before operational use.

## Backend tests

The backend tests use an in-memory SQLite database and do not require a running
PostgreSQL service. From `src/backend`, install the development dependencies
and run:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

## Run with Docker Compose

From the project root, run `docker compose up --build`. The Angular interface is
available at `http://localhost:4200`, and the backend API documentation at
`http://localhost:8001/docs`. Nginx serves the frontend and proxies `/api/v1`
requests to the backend container.

## GCP VM deployment

The initial GCP deployment uses Terraform to provision one Ubuntu 24.04
Compute Engine VM (`e2-standard-2`) in `europe-west1`, a static external IP,
and a separate 100 GB persistent disk for PostgreSQL and model artifacts.
Docker Compose runs the frontend, API, and PostgreSQL on a private container
network; only the frontend's HTTP port is exposed. The SSH firewall rule is
restricted to the CIDR supplied during setup, and PostgreSQL has no public
port.

### Provision the VM

Install Terraform and the Google Cloud CLI, select a GCP project with billing
enabled, then authenticate Terraform:

```bash
gcloud auth application-default login
gcloud config set project YOUR_GCP_PROJECT_ID
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars` with the project ID, your OpenSSH **public** key, and
your public IP in CIDR form (for example `203.0.113.10/32`). Review and create
the infrastructure:

```bash
terraform init
terraform plan
terraform apply
terraform output -raw public_ip
```

Terraform enables the Compute Engine and IAM APIs. The VM startup script
installs Docker Compose and mounts the persistent data disk at
`/mnt/absenteeism-data`. Wait for startup to finish before deploying the app.
The Terraform state file is local and excluded from Git; keep it private and
back it up. The data disk has Terraform deletion protection enabled.

### Deploy the application

Connect using the SSH user and zone from `terraform.tfvars` (the defaults are
`deploy` and `europe-west1-b`), then clone this repository into the VM using a
repository URL the VM can access:

```bash
gcloud compute ssh deploy@absenteeism-vm --zone europe-west1-b
sudo mkdir -p /opt/absenteeism-prediction
sudo chown deploy:deploy /opt/absenteeism-prediction
git clone YOUR_REPOSITORY_URL /opt/absenteeism-prediction
cd /opt/absenteeism-prediction
cp deploy/env.production.example .env
chmod 600 .env
```

Edit `.env` before starting the services. Set unique random values for
`SECRET_KEY`, `POSTGRES_PASSWORD`, and `INITIAL_ADMIN_PASSWORD`; for example,
generate hexadecimal secrets with `openssl rand -hex 32`. Use the same
hexadecimal value in `POSTGRES_PASSWORD` and the password portion of
`DATABASE_URL`. Then build and start the production stack:

```bash
sudo docker compose --env-file .env -f docker-compose.prod.yml up -d --build
sudo docker compose --env-file .env -f docker-compose.prod.yml ps
```

The application is available at `http://VM_STATIC_IP`. PostgreSQL data and
model artifacts persist on the attached data disk across VM restarts. This
setup does **not** configure automated backups or HTTPS. The IP-only endpoint
uses plain HTTP, so do not use real employee data or credentials until HTTPS
and tested database backups have been configured.
