# Docker and Application Deployment

Docker is a containerization platform that packages applications and their dependencies into portable containers.

## Containers and Images

A Docker image is a read-only template used to create containers. A container is a running instance of an image.

## Dockerfile

A Dockerfile contains instructions for building an application image. Common instructions include FROM, WORKDIR, COPY, RUN, EXPOSE, and CMD.

## Docker Compose

Docker Compose manages multi-container applications using a YAML configuration file.

It allows developers to define services, networks, volumes, and environment variables.

## Environment Variables

Environment variables configure applications without hardcoding sensitive information or deployment-specific settings into source code.

Secrets such as API keys should not be committed to source control.

## Container Networking

Docker containers can communicate through shared networks using service names as hostnames.

## Deployment

Deployment makes an application accessible in a target environment. Backend APIs, frontend applications, and databases may run as separate services.

## Health Checks

Health checks help determine whether an application or service is operating correctly.

## Applications

Docker is widely used for local development, continuous integration, testing, microservices, and production deployment.
