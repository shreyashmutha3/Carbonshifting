# Deployment Guide

ConstructAI uses Docker and Kubernetes for scalable deployments.

## Prerequisites
- Docker Engine
- Kubernetes cluster (EKS/AKS/GKE)
- Helm (Optional for Neo4j/Postgres)

## Deployment Steps
1. Apply the namespace and core deployments: `kubectl apply -f deploy/kubernetes/`
2. Ensure secrets are injected via Azure KeyVault, AWS Secrets Manager, or Kubernetes Secrets.
3. Apply the ingress controller.
4. Verify liveness probes via the **Admin Dashboard** in Streamlit or by curling `http://<backend-url>/live`.

## Backup & Recovery
Run `/deploy/scripts/backup.sh` to trigger automated dumps of PostgreSQL, Neo4j, and MinIO.
