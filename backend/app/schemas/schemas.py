from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr

from app.models.models import FinanceStatus, Origem, PipePhase, SituacaoAto, TipoAtividade, UserRole


class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'


class LoginInput(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: UserRole

    class Config:
        from_attributes = True


class RequestCreate(BaseModel):
    origem: Origem
    numero_processo: str
    cliente_final: str
    parte_contraria: str
    tipo_atividade: TipoAtividade
    data_limite_solicitada: datetime


class RequestUpdate(BaseModel):
    fase: Optional[PipePhase] = None
    data_limite_aprovada: Optional[datetime] = None
    motivo_ajuste_prazo: Optional[str] = None
    data_execucao: Optional[datetime] = None
    responsavel_dm_id: Optional[int] = None
    situacao_ato: Optional[SituacaoAto] = None
    motivo: Optional[str] = None
    ato_vinculado_id: Optional[int] = None


class RequestOut(BaseModel):
    id: int
    fase: PipePhase
    origem: Origem
    numero_processo: str
    cliente_final: str
    parte_contraria: str
    tipo_atividade: TipoAtividade
    data_limite_solicitada: datetime
    data_limite_aprovada: datetime
    motivo_ajuste_prazo: Optional[str]
    data_execucao: Optional[datetime]
    responsavel_dm_id: Optional[int]
    situacao_ato: Optional[SituacaoAto]
    motivo: Optional[str]
    ato_vinculado_id: Optional[int]
    status_sla: str

    class Config:
        from_attributes = True


class CommentCreate(BaseModel):
    body: str


class BillingOut(BaseModel):
    id: int
    referencia_solicitacao_id: int
    numero_processo: str
    cliente_final: str
    parte_contraria: str
    tipo_atividade: TipoAtividade
    data_execucao: datetime
    valor_unitario: float
    competencia: str
    status_financeiro: FinanceStatus

    class Config:
        from_attributes = True
