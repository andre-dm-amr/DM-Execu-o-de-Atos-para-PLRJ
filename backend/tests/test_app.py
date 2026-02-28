from datetime import datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker

from app.api.deps import get_db
from app.core.security import get_password_hash
from app.db.base import Base
from app.main import app
from app.models.models import Origem, TipoAtividade, User, UserRole

engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
TestingSessionLocal = sessionmaker(bind=engine)
Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def setup_module():
    db = TestingSessionLocal()
    db.add(User(name='DM', email='dm@test.com', password_hash=get_password_hash('123456'), role=UserRole.DM))
    db.add(User(name='PLRJ', email='plrj@test.com', password_hash=get_password_hash('123456'), role=UserRole.PLRJ))
    db.commit()
    db.close()


def token(email, password='123456'):
    r = client.post('/api/auth/login', json={'email': email, 'password': password})
    assert r.status_code == 200
    return r.json()['access_token']


def test_auth_login():
    t = token('dm@test.com')
    r = client.get('/api/auth/me', headers={'Authorization': f'Bearer {t}'})
    assert r.status_code == 200
    assert r.json()['role'] == 'DM'


def test_create_request_plrj():
    t = token('plrj@test.com')
    payload = {
        'origem': Origem.PLRJ.value,
        'numero_processo': '123',
        'cliente_final': 'Cliente X',
        'parte_contraria': 'Parte Y',
        'tipo_atividade': TipoAtividade.PROTOCOLO.value,
        'data_limite_solicitada': (datetime.utcnow() + timedelta(days=1)).isoformat(),
    }
    r = client.post('/api/requests', json=payload, headers={'Authorization': f'Bearer {t}'})
    assert r.status_code == 200


def test_completion_rule_and_billing_creation():
    plrj = token('plrj@test.com')
    dm = token('dm@test.com')
    payload = {
        'origem': 'PLRJ',
        'numero_processo': '999',
        'cliente_final': 'Cliente B',
        'parte_contraria': 'Parte C',
        'tipo_atividade': 'AUDIENCIA_PRESENCIAL',
        'data_limite_solicitada': (datetime.utcnow() + timedelta(days=2)).isoformat(),
    }
    req = client.post('/api/requests', json=payload, headers={'Authorization': f'Bearer {plrj}'}).json()

    bad = client.patch(f"/api/requests/{req['id']}", json={'fase': 'CONCLUIDO'}, headers={'Authorization': f'Bearer {dm}'})
    assert bad.status_code == 422

    ok = client.patch(
        f"/api/requests/{req['id']}",
        json={
            'fase': 'CONCLUIDO',
            'data_execucao': datetime.utcnow().isoformat(),
            'responsavel_dm_id': 1,
            'situacao_ato': 'EXECUTADO',
        },
        headers={'Authorization': f'Bearer {dm}'},
    )
    assert ok.status_code == 200

    bill = client.get('/api/billing', headers={'Authorization': f'Bearer {dm}'})
    assert bill.status_code == 200
    assert len(bill.json()) >= 1
