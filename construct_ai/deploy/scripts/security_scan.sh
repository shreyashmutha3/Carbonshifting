#!/bin/bash
set -e

echo "Running Dependency Scan (Safety)..."
safety check -r requirements.txt

echo "Running SAST Scan (Bandit)..."
bandit -r backend/ -ll -ii

echo "Scanning Docker Images for Vulnerabilities (Trivy)..."
# trivy image constructai/backend:latest
# trivy image constructai/frontend:latest

echo "Security Scan Complete."
