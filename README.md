# dm-plrj-ops (MVP)

MVP full-stack para fluxo Pipe 1 (operacional) + Pipe 2 (faturamento interno).

## Stack
- Backend: FastAPI + SQLAlchemy + Postgres + Alembic
- Frontend: Next.js (App Router)
- Auth: JWT + RBAC (DM/PLRJ)
- Upload local: `/uploads`

## Subir com Docker
```bash
docker compose up --build
```

Serviços:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000/docs

## Usuários seed
- DM: `dm@local.dev` / `123456`
- PLRJ: `plrj@local.dev` / `123456`

## Backend local
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python seed.py
uvicorn app.main:app --reload
```

## Testes
```bash
cd backend
pytest
```

## Regras implementadas
- Pipe 1 com fases e validações de conclusão/situação.
- DM pode ajustar prazo aprovado com motivo e audit log.
- Cálculo de SLA e endpoint de alertas para DM (stub de e-mail).
- Pipe 2 criado automaticamente em conclusão com `situacao_ato=EXECUTADO`.
- Relatório por competência/período em CSV/PDF (somente DM).
