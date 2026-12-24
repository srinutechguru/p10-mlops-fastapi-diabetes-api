What This Project Is & Real-Time Use Cases
What it does: Downloads the Pima Indians diabetes dataset, trains a RandomForestClassifier (diabetes_model.pkl) in the Docker builder stage, exposes it behind a validated FastAPI + Uvicorn REST API (/ info, /health Kubernetes probes, /metrics Prometheus counter, POST /predict JSON inference), and promotes the immutable container image across 6 isolated Kubernetes environments (dev → prod).

Real-Time Use Cases:

Healthcare risk-scoring and clinical triage inference APIs.

Real-time fraud-detection and credit-scoring ML microservices.

Automated ML model packaging, observability, and GitOps promotion pipelines across dev → prod.


[ Training Dataset (CSV) ] ──▶ train.py ──▶ diabetes_model.pkl
                                                  │
                                                  ▼ (Baked in Stage 1 of Dockerfile)
[ Client / curl / UI ] ──▶ FastAPI + Uvicorn (srinutechguru/p10-mlops-diabetes-api:v1.0.0)
                                 ├── GET  /         (API info)
                                 ├── GET  /health   (K8s probes)
                                 ├── GET  /metrics  (Prometheus :9090)
                                 └── POST /predict  (ML inference)


p10-mlops-fastapi-diabetes-api/
├── app/
│   ├── train.py
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── k8s/
│   ├── base/
│   │   ├── kustomization.yaml
│   │   ├── namespace.yaml
│   │   └── app.yaml
│   └── overlays/
│       ├── dev/kustomization.yaml
│       ├── qa/kustomization.yaml
│       ├── perf/kustomization.yaml
│       ├── uat/kustomization.yaml
│       ├── pre-prod/kustomization.yaml
│       └── prod/kustomization.yaml
├── argocd/
│   └── applicationset.yaml
├── scripts/
│   ├── build-and-load.sh
│   ├── validate.sh
│   └── autofix.sh
├── docs/
│   ├── local_instructions_execution_validation.txt
│   ├── jenkins_instructions_execution_validation.txt
│   └── jenkins.gitops_instructions_execution_validation.txt
├── .env.example
├── .gitignore
├── .gitignore.example
├── Jenkinsfile
├── Jenkinsfile.gitops
└── README.md


# p10-mlops-fastapi-diabetes-api

Production-grade **MLOps Diabetes Prediction API** (`scikit-learn` `RandomForestClassifier` + **FastAPI** + **Prometheus** `/metrics` + **KinD** `cka` + **ArgoCD**) branded for **SrinuTechGuru**.

## Endpoints
- `GET /` — API metadata & environment
- `GET /health` — Kubernetes readiness/liveness probe
- `GET /metrics` — Prometheus counter (`srinutechguru_p10_predictions_total`)
- `POST /predict` — Real-time ML inference

## Quick Start
```bash
cp .env.example .env
chmod +x scripts/*.sh
./scripts/autofix.sh
./scripts/validate.sh
docker build -t srinutechguru/p10-mlops-diabetes-api:v1.0.0 ./app
docker run -d --name p10-mlops -p 8000:8000 srinutechguru/p10-mlops-diabetes-api:v1.0.0
