# RIBA backend implementation notes

FastAPI prototype for student observations, check-ins and related API workflows. Read the [repository overview](../README.md) first for startup requirements and project scope.

## Source layout

- `app/api/v1/endpoints/`: auth, chat, observation, risk and teacher-panel routes.
- `app/schemas/`: Pydantic request/response models.
- `app/services/`: anonymization, NLP, notification and risk interfaces.
- `app/repositories/`: user, chat, observation and Firestore access.
- `app/integrations/`: Firebase, LLM and n8n clients.

## Important implementation boundaries

- `app/integrations/firebase_client.py` imports `firebase_admin`; add that dependency to the development environment. It is missing from the committed requirements file.
- Inspect Firebase initialization and supply valid credentials before importing the application. A successful container build alone does not establish working authentication or persistence.
- `/api/v1/auth/login` currently returns a simulated token. It is not password verification.
- `RiskScoringService.calculate_risk_score()` returns a fixed `0.5`; the observation and daily check-in routes contain separate simple normalization formulas.
- The LLM integration returns placeholder strings. The presence of a client class does not mean a model provider is connected.
- API shapes should be checked in the route source and, once startup works, `/docs`. The previous documentation listed routes that did not match the current source.

## Intended local launch

From `backend/`, after dependency and credential configuration:

```sh
python -m uvicorn app.main:app --reload
```

This review does not claim a successful integration run. There is no verified production deployment or clinical assessment model represented here.

## Rights

All rights reserved. This repository is a fork; preserve the upstream history and attribution.
