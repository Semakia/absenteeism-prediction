# Employee Absence Prediction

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

## Repository Contents

## Backend tests

The backend tests use an in-memory SQLite database and do not require a running
PostgreSQL service. From `src/backend`, install the development dependencies
and run:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Model training compares Logistic Regression and Random Forest using stratified
cross-validation (up to five folds), selects the highest mean ROC-AUC, then
reports final metrics on a separate held-out test split. The comparison is
available in the active-model dashboard and in the data/model API responses.

## Run with Docker Compose

From the project root, run `docker compose up --build`. The Angular interface is
available at `http://localhost:4200`, and the backend API documentation at
`http://localhost:8001/docs`. Nginx serves the frontend and proxies `/api/v1`
requests to the backend container.
