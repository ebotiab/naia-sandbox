# Codex check 9b

1. `backend/src/naia_sandbox/api/main.py` defines the FastAPI application.
2. `backend/src/naia_sandbox/api/routes.py` holds the API router and its route handlers.
3. `backend/src/naia_sandbox/db/migrations/0001_initial.sql` creates the messages table and inserts its first row.
4. `backend/tests/conftest.py` contains shared pytest fixtures for the backend.
5. `frontend/src/main.tsx` is the React entry point and imports the root `App` component.
6. `frontend/src/api/client.ts` creates the typed API client using types from the generated schema alongside it.
7. `frontend/e2e/home.spec.ts` tests the visor's message list with a mocked API response.
8. `.github/workflows/ci.yml` defines the repository's CI workflow.
9. `docker-compose.yml` defines the local PostgreSQL service.
10. `project.mk` holds project-specific Make targets and is included by the root `Makefile`.
