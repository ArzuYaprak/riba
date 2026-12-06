# RIBA — Student Observation API Prototype

Forked FastAPI prototype for student check-ins, teacher observations and risk-scoring workflows.

**Türkçe:** Öğrenci check-in kayıtları, öğretmen gözlemleri ve risk puanlama akışları için FastAPI prototipi; çatallanmış takım deposu.

## Technology

Python · FastAPI · Pydantic · Firebase Admin / Firestore · Docker

## What it demonstrates

- Separate HTTP routes, schemas, services, repositories and integrations.
- Define authentication, chat/check-in, observation, risk and teacher-panel route groups.
- Include health checks, API documentation and container configuration.
- Provide initial observation/check-in scoring flows and Firestore repository interfaces.

## Getting started

This fork is a development prototype. Before attempting startup, reconcile dependencies and Firebase configuration. `firebase_admin` is imported by the application but is absent from `backend/requirements.txt`.

```sh
cd backend
python -m venv .venv
# Activate the environment for your shell.
python -m pip install -r requirements.txt
python -m pip install firebase-admin
python -m uvicorn app.main:app --reload
```

Firebase credentials and a valid project configuration are also required by the initialization code. After resolving startup requirements, the intended URLs are `/health`, `/docs` and `/redoc` on port 8000. The API prefix is `/api/v1`. See [backend notes](backend/README.md) for the implementation boundaries.

## Code map

- [`backend/app/main.py`](<backend/app/main.py>): FastAPI setup, CORS and health route
- [`backend/app/api/v1/router.py`](<backend/app/api/v1/router.py>): route group registration
- [`backend/app/schemas`](<backend/app/schemas>): request and response models
- [`backend/app/services`](<backend/app/services>): analysis and scoring services
- [`backend/app/repositories`](<backend/app/repositories>): persistence layer
- [`backend/app/integrations`](<backend/app/integrations>): external-service interfaces

## Current scope

This repository is a fork; its presence does not establish sole authorship or an individual contribution history. Text risk scoring returns a fixed `0.5`, and the LLM client returns placeholder strings. Login includes a simulated token path. Several integrations are stubs, so the current code does not establish a production-ready authentication or AI system. This code concerns student observation workflows; it should not be described as a liver-disease detection model. Existing rights notices are retained: all rights reserved.
