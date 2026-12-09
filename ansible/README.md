# NovaCart - Ansible Automation

## Project Overview

This Ansible implementation automates the configuration
and local deployment of the NovaCart e-commerce platform
as part of the Digital Egypt Pioneers Initiative (DEPI)
DevOps graduation project.

## Architecture

Ansible Control Node
    |
    |-- Common Role
    |-- Docker Role
    |-- Deployment Role
            |
            |-- PostgreSQL Database
            |-- Django Backend
            |-- Angular Frontend
            |-- Nginx
            |-- Persistent Media Storage

## Technologies

- Ansible
- Ubuntu Linux
- Docker Engine
- Docker Compose V2
- Docker Buildx
- PostgreSQL
- Django
- Angular
- Nginx
- Git and GitHub

## Directory Structure

    ansible/
    |-- ansible.cfg
    |-- README.md
    |-- inventories/
    |   `-- local/
    |       `-- hosts.ini
    |-- playbooks/
    |   `-- site.yml
    `-- roles/
        |-- common/
        |-- docker/
        `-- deploy/
            |-- tasks/
            |-- files/
                |-- docker-compose.override.yml
                |-- seed_novacart.py
                `-- product-images/

## Prerequisites

- Ubuntu with systemd
- Internet access
- Git
- Ansible
- Sudo privileges
- Sufficient disk space
- Available local ports 80 and 8000

The Docker role uses Ubuntu APT packages.
Docker Compose 2.24.4 or later is required.

Install the initial requirements:

    sudo apt update
    sudo apt install -y git ansible

## Clone the Repository

    git clone https://github.com/MostafaElshplangy/DevOps-Project.git
    cd DevOps-Project
    git checkout feature/ansible
    cd ansible

## Validate the Playbook

    ansible-playbook playbooks/site.yml --syntax-check

## Deploy NovaCart

    ansible-playbook playbooks/site.yml --ask-become-pass

For environments with existing noninteractive sudo access:

    ansible-playbook playbooks/site.yml

## Ansible Roles

### Common Role

- Updates the APT package cache.
- Installs essential system packages.

### Docker Role

- Installs Docker Engine.
- Installs Docker Compose V2.
- Installs Docker Buildx.
- Enables and starts the Docker service.
- Verifies installed versions.

### Deployment Role

- Validates Docker Compose configuration.
- Starts PostgreSQL.
- Waits for database readiness.
- Deploys the Django backend.
- Applies database migrations.
- Configures persistent media storage.
- Creates missing demo data.
- Deploys the Angular frontend.
- Performs HTTP health checks.
- Displays container status.

## Demo Data

The seed script creates:

- One demo seller.
- Two product categories.
- Five demonstration products.
- Five bundled product images.

Existing products, prices, stock quantities and
custom images are preserved on repeated deployments.

No real administrator or customer credentials
are included in the Ansible seed script.

## Persistent Storage

Docker named volumes preserve PostgreSQL data
and uploaded media across container recreation.

Do not remove volumes unless data deletion
is explicitly intended.

## Application Access

Frontend:

    http://localhost/

Products:

    http://localhost/products

Backend API:

    http://localhost:8000/api/products/

Django Admin:

    http://localhost:8000/admin/

The application is accessible inside the local
Ubuntu environment through the loopback interface.

## Rebuild Application Images

After updating backend or frontend source code:

    ansible-playbook playbooks/site.yml \
      --ask-become-pass \
      -e novacart_rebuild=true

## Verify Deployment

From the repository root:

    sudo docker compose \
      -f infrastructure/docker-compose.yml \
      -f ansible/roles/deploy/files/docker-compose.override.yml \
      ps

## Health Checks

The playbook verifies:

- PostgreSQL readiness.
- Backend API response.
- Frontend HTTP response.
- Products API through Nginx.
- Availability of all five bundled product images.
- Demo product and image records.

## Idempotency

Repeated execution avoids unnecessary container
recreation and duplicate demo data.

Existing catalog information is preserved.

Actual infrastructure changes and package cache
updates may legitimately report changed tasks.

## Stop the Application

From the repository root:

    sudo docker compose \
      -f infrastructure/docker-compose.yml \
      -f ansible/roles/deploy/files/docker-compose.override.yml \
      down

This stops the application without intentionally
deleting its persistent volumes.

## Security Considerations

- Application ports are bound to 127.0.0.1.
- Privilege escalation is limited to tasks and
  roles that require elevated access.
- The demo seller has an unusable password.
- Real account credentials are not seeded.

This configuration is intended for local development
and demonstration only.

DEBUG=True and the existing development database
credentials must not be used in production.

Production deployments require secret management,
HTTPS, appropriate host settings and secure media serving.

## Testing Status

Local deployment has been tested on Ubuntu 26.04
with Ansible, Docker Engine and Docker Compose.

A separate clean-machine deployment test is required
to confirm fresh-environment compatibility.

AWS deployment is outside the scope of this
local Ansible implementation.

## Project

NovaCart - DEPI DevOps Graduation Project
