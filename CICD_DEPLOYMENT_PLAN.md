# CI/CD & Deployment Implementation Plan

This document outlines the plan to containerize the application, set up a CI/CD pipeline using GitHub Actions, and deploy to Google Cloud Platform (GCP) Compute Engine using Nginx as a reverse proxy.

## Phase 1: Dockerization

We will containerize both the backend (Django) and frontend (React/Vite).

### 1. Backend Dockerfile (`backend/Dockerfile`)
- **Base Image**: `python:3.11-slim`
- **Steps**:
    - Install system dependencies.
    - Install Python dependencies from `requirements.txt`.
    - Copy application code.
    - Collect static files (if needed for Django admin).
    - **Command**: Run Gunicorn server.

### 2. Frontend Dockerfile (`frontend/Dockerfile`)
- **Multi-stage Build**:
    - **Stage 1 (Build)**: `node:18-alpine`. Install dependencies and run `npm run build`.
    - **Stage 2 (Serve)**: `nginx:alpine`. Copy build artifacts from Stage 1 to Nginx html directory. Copy custom Nginx config.

### 3. Nginx Configuration (`nginx/default.conf`)
- Create a configuration to:
    - Serve static frontend files.
    - Proxy `/api/` requests to the backend container.
    - Handle React Router (fallback to `index.html` for 404s).

### 4. Docker Compose (`docker-compose.yml`)
- Define services: `backend`, `frontend` (which includes Nginx), and optionally `db` (if not using a managed Cloud SQL).
- Network configuration to allow communication between containers.

## Phase 2: Google Cloud Platform (GCP) Setup

### 1. Project & Artifact Registry
- Create a GCP Project.
- Enable **Artifact Registry API** and **Compute Engine API**.
- Create a Docker repository in Artifact Registry to store images.

### 2. Compute Engine VM
- Create a VM instance (e.g., `e2-medium` or `e2-small` depending on load).
- OS: Ubuntu 22.04 LTS (recommended).
- **Firewall Rules**: Allow HTTP (80) and HTTPS (443) traffic.

### 3. VM Preparation
- SSH into the VM.
- Install **Docker** and **Docker Compose**.
- Authenticate Docker with Google Artifact Registry (`gcloud auth configure-docker`).

## Phase 3: GitHub Actions CI/CD Pipeline

We will create a workflow file `.github/workflows/deploy.yml`.

### 1. Secrets Configuration
Add the following secrets to the GitHub repository:
- `GCP_PROJECT_ID`: Your Google Cloud Project ID.
- `GCP_SA_KEY`: Service Account JSON key with permissions to push to Artifact Registry.
- `VM_IP`: Public IP address of the Compute Engine VM.
- `SSH_PRIVATE_KEY`: Private SSH key to access the VM.
- `SSH_USERNAME`: Username for the SSH connection.

### 2. Workflow Steps
- **Trigger**: On push to `main` branch.
- **Job 1: Build & Push**:
    - Checkout code.
    - Authenticate to Google Cloud.
    - Build Backend and Frontend Docker images.
    - Push images to Google Artifact Registry.
- **Job 2: Deploy**:
    - SSH into the VM.
    - Pull the latest images from Artifact Registry.
    - Run `docker-compose down` and `docker-compose up -d`.
    - (Optional) Run database migrations.

## Phase 4: Domain & SSL (Optional but Recommended)
- Point your domain's DNS A record to the VM's external IP.
- Use **Certbot** on the VM (or a separate Nginx container) to auto-generate and renew Let's Encrypt SSL certificates.

---

## Action Plan

1.  **Create Dockerfiles**: I will create `backend/Dockerfile`, `frontend/Dockerfile`, and `nginx/default.conf`.
2.  **Create Docker Compose**: I will create `docker-compose.yml` in the root.
3.  **Create GitHub Workflow**: I will create `.github/workflows/deploy.yml`.
4.  **Review**: You will review the files and we can proceed to test locally.
