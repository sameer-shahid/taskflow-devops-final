# TaskFlow — CSC418 DevOps Final Term Lab

3-tier TaskFlow application for Muhammad Sameer Shahid (SP23-BSE-128).

- Frontend: Nginx static UI on port 80
- Backend: Flask REST API on port 5000
- Database: PostgreSQL 15 with persistent volume

## Local Docker Compose

```bash
docker compose up -d --build
open http://localhost
```

## Kubernetes (Docker Desktop)

```bash
kind create cluster --name taskflow --config kind-config.yaml
kind load docker-image x-sameer-shahid/taskflow-frontend:latest --name taskflow
kind load docker-image x-sameer-shahid/taskflow-backend:latest --name taskflow
kind load docker-image x-sameer-shahid/taskflow-db:latest --name taskflow
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/postgres.yaml -f k8s/backend.yaml -f k8s/frontend.yaml
kubectl get pods -n taskflow
kubectl get svc -n taskflow
open http://localhost:30080
```

## Selenium tests

```bash
python3 tests/test_selenium.py http://localhost
```
