import csv
import io
import os
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_dm
from app.core.config import settings
from app.core.security import create_access_token, verify_password
from app.db.session import get_db
from app.models.models import BillingItem, Comment, PipePhase, Request, User, UserRole
from app.schemas.schemas import BillingOut, CommentCreate, LoginInput, RequestCreate, RequestOut, RequestUpdate, Token, UserOut
from app.services.domain import add_audit, compute_sla, create_billing_if_needed, validate_transition

router = APIRouter()


@router.post('/auth/login', response_model=Token)
def login(data: LoginInput, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email))
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail='Credenciais inválidas')
    return Token(access_token=create_access_token(str(user.id)))


@router.get('/auth/me', response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.post('/requests', response_model=RequestOut)
def create_request(payload: RequestCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.role not in [UserRole.PLRJ, UserRole.DM]:
        raise HTTPException(status_code=403)
    req = Request(**payload.model_dump(), data_limite_aprovada=payload.data_limite_solicitada)
    req.status_sla = compute_sla(req)
    db.add(req)
    db.commit()
    db.refresh(req)
    return req


@router.get('/requests', response_model=list[RequestOut])
def list_requests(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    items = db.scalars(select(Request).order_by(Request.id.desc())).all()
    for i in items:
        i.status_sla = compute_sla(i)
    return items


@router.patch('/requests/{request_id}', response_model=RequestOut)
def update_request(request_id: int, payload: RequestUpdate, db: Session = Depends(get_db), user: User = Depends(require_dm)):
    req = db.get(Request, request_id)
    if not req:
        raise HTTPException(status_code=404)
    data = payload.model_dump(exclude_unset=True)

    if 'data_limite_aprovada' in data and req.fase != PipePhase.CONCLUIDO:
        if not data.get('motivo_ajuste_prazo'):
            raise HTTPException(status_code=422, detail='motivo_ajuste_prazo é obrigatório')
        add_audit(db, req.id, user, 'AJUSTE_PRAZO', data['motivo_ajuste_prazo'])

    for k, v in data.items():
        setattr(req, k, v)

    validate_transition(req)
    req.status_sla = compute_sla(req)
    create_billing_if_needed(db, req)
    db.commit()
    db.refresh(req)
    return req


@router.post('/requests/{request_id}/comments')
def add_comment(request_id: int, payload: CommentCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not db.get(Request, request_id):
        raise HTTPException(status_code=404)
    comment = Comment(request_id=request_id, author_id=user.id, body=payload.body)
    db.add(comment)
    db.commit()
    return {'ok': True}


@router.post('/requests/{request_id}/attachments')
def upload_attachment(request_id: int, file: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not db.get(Request, request_id):
        raise HTTPException(status_code=404)
    os.makedirs(settings.upload_dir, exist_ok=True)
    filename = f"{request_id}_{int(datetime.utcnow().timestamp())}_{file.filename}"
    path = os.path.join(settings.upload_dir, filename)
    with open(path, 'wb') as f:
        f.write(file.file.read())
    from app.models.models import Attachment

    db.add(Attachment(request_id=request_id, path=path, filename=file.filename))
    db.commit()
    return {'path': path}


@router.get('/billing', response_model=list[BillingOut])
def list_billing(db: Session = Depends(get_db), user: User = Depends(require_dm)):
    return db.scalars(select(BillingItem).order_by(BillingItem.id.desc())).all()


@router.get('/reports/export')
def export_report(
    competencia: str | None = None,
    inicio: str | None = None,
    fim: str | None = None,
    formato: str = 'csv',
    db: Session = Depends(get_db),
    user: User = Depends(require_dm),
):
    q = select(BillingItem)
    if competencia:
        q = q.where(BillingItem.competencia == competencia)
    if inicio and fim:
        dt_i, dt_f = datetime.fromisoformat(inicio), datetime.fromisoformat(fim) + timedelta(days=1)
        q = q.where(BillingItem.data_execucao >= dt_i, BillingItem.data_execucao < dt_f)
    rows = db.scalars(q).all()

    if formato == 'pdf':
        buf = io.BytesIO()
        c = canvas.Canvas(buf, pagesize=A4)
        y = 800
        c.drawString(40, y, 'Relatório - Atos Executados')
        y -= 30
        for r in rows:
            c.drawString(40, y, f"{r.numero_processo} | {r.tipo_atividade.value} | R$ {r.valor_unitario}")
            y -= 20
            if y < 40:
                c.showPage()
                y = 800
        c.save()
        buf.seek(0)
        return StreamingResponse(buf, media_type='application/pdf')

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['solicitacao_id', 'numero_processo', 'cliente_final', 'parte_contraria', 'tipo_atividade', 'data_execucao', 'valor_unitario', 'competencia', 'status_financeiro'])
    for r in rows:
        writer.writerow([r.referencia_solicitacao_id, r.numero_processo, r.cliente_final, r.parte_contraria, r.tipo_atividade.value, r.data_execucao.isoformat(), r.valor_unitario, r.competencia, r.status_financeiro.value])
    return StreamingResponse(iter([output.getvalue()]), media_type='text/csv')


@router.get('/alerts/due-soon')
def alerts(db: Session = Depends(get_db), user: User = Depends(require_dm)):
    now = datetime.utcnow()
    soon = now + timedelta(hours=4)
    upcoming = db.scalars(select(Request).where(Request.fase == PipePhase.EM_EXECUCAO, Request.data_limite_aprovada <= soon, Request.data_limite_aprovada >= now)).all()
    late = db.scalars(select(Request).where(Request.fase == PipePhase.EM_EXECUCAO, Request.data_limite_aprovada < now)).all()
    return {
        'email_stub': 'EMAIL_NOTIFIER=console',
        'vence_em_4h': [x.id for x in upcoming],
        'atrasados': [x.id for x in late],
    }
