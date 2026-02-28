from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.models import (
    AuditLog,
    BillingItem,
    FinanceStatus,
    PipePhase,
    Request,
    SituacaoAto,
    SlaStatus,
    TipoAtividade,
    User,
)

PRICE_TABLE = {
    TipoAtividade.PROTOCOLO: 30,
    TipoAtividade.AUDIENCIA_PRESENCIAL: 200,
    TipoAtividade.AUDIENCIA_VIRTUAL: 180,
    TipoAtividade.COPIA: 30,
}


def is_business_late(limit: datetime, compared: datetime) -> bool:
    if compared <= limit:
        return False
    d = limit.date() + timedelta(days=1)
    while d <= compared.date():
        if d.weekday() < 5:
            return True
        d += timedelta(days=1)
    return False


def compute_sla(request: Request) -> SlaStatus:
    now = datetime.utcnow()
    if request.fase == PipePhase.CONCLUIDO and request.data_execucao:
        return SlaStatus.CONCLUIDO_COM_ATRASO if is_business_late(request.data_limite_aprovada, request.data_execucao) else SlaStatus.CONCLUIDO_NO_PRAZO
    return SlaStatus.EM_ATRASO if is_business_late(request.data_limite_aprovada, now) else SlaStatus.NO_PRAZO


def validate_transition(req: Request):
    if req.fase == PipePhase.CONCLUIDO:
        if not req.data_execucao or not req.responsavel_dm_id or not req.situacao_ato:
            raise HTTPException(status_code=422, detail='Conclusão exige data_execucao, responsavel_dm e situacao_ato')
    if req.situacao_ato and req.situacao_ato != SituacaoAto.EXECUTADO and not req.motivo:
        raise HTTPException(status_code=422, detail='Situação não executado exige motivo')
    if req.situacao_ato == SituacaoAto.DUPLICADO and not req.ato_vinculado_id:
        raise HTTPException(status_code=422, detail='Duplicado exige ato_vinculado_id')


def create_billing_if_needed(db: Session, req: Request):
    if req.fase == PipePhase.CONCLUIDO and req.situacao_ato == SituacaoAto.EXECUTADO:
        existing = db.scalar(select(BillingItem).where(BillingItem.referencia_solicitacao_id == req.id))
        if existing:
            return
        competencia = req.data_execucao.strftime('%m/%Y')
        item = BillingItem(
            referencia_solicitacao_id=req.id,
            numero_processo=req.numero_processo,
            cliente_final=req.cliente_final,
            parte_contraria=req.parte_contraria,
            tipo_atividade=req.tipo_atividade,
            data_execucao=req.data_execucao,
            valor_unitario=PRICE_TABLE[req.tipo_atividade],
            competencia=competencia,
            status_financeiro=FinanceStatus.A_FATURAR,
        )
        db.add(item)


def add_audit(db: Session, request_id: int, user: User, action: str, detail: str):
    db.add(AuditLog(request_id=request_id, user_id=user.id, action=action, detail=detail))
