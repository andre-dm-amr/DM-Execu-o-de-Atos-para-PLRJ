import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class UserRole(str, enum.Enum):
    DM = 'DM'
    PLRJ = 'PLRJ'


class PipePhase(str, enum.Enum):
    EM_EXECUCAO = 'EM_EXECUCAO'
    CONCLUIDO = 'CONCLUIDO'
    REDESIGNADO = 'REDESIGNADO'
    CANCELADO = 'CANCELADO'
    DUPLICADO = 'DUPLICADO'


class Origem(str, enum.Enum):
    PLRJ = 'PLRJ'
    DM = 'DM'


class TipoAtividade(str, enum.Enum):
    PROTOCOLO = 'PROTOCOLO'
    AUDIENCIA_PRESENCIAL = 'AUDIENCIA_PRESENCIAL'
    AUDIENCIA_VIRTUAL = 'AUDIENCIA_VIRTUAL'
    COPIA = 'COPIA'


class SituacaoAto(str, enum.Enum):
    EXECUTADO = 'EXECUTADO'
    REDESIGNADO = 'REDESIGNADO'
    CANCELADO = 'CANCELADO'
    DUPLICADO = 'DUPLICADO'


class SlaStatus(str, enum.Enum):
    NO_PRAZO = 'NO_PRAZO'
    EM_ATRASO = 'EM_ATRASO'
    CONCLUIDO_NO_PRAZO = 'CONCLUIDO_NO_PRAZO'
    CONCLUIDO_COM_ATRASO = 'CONCLUIDO_COM_ATRASO'


class FinanceStatus(str, enum.Enum):
    A_FATURAR = 'A_FATURAR'
    FATURADO = 'FATURADO'
    PAGO = 'PAGO'
    NAO_FATURAVEL = 'NAO_FATURAVEL'


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), nullable=False)


class Request(Base):
    __tablename__ = 'requests'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    fase: Mapped[PipePhase] = mapped_column(Enum(PipePhase), default=PipePhase.EM_EXECUCAO)
    origem: Mapped[Origem] = mapped_column(Enum(Origem), nullable=False)
    numero_processo: Mapped[str] = mapped_column(String(120), nullable=False)
    cliente_final: Mapped[str] = mapped_column(String(120), nullable=False)
    parte_contraria: Mapped[str] = mapped_column(String(120), nullable=False)
    tipo_atividade: Mapped[TipoAtividade] = mapped_column(Enum(TipoAtividade), nullable=False)
    data_limite_solicitada: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    data_limite_aprovada: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    motivo_ajuste_prazo: Mapped[str | None] = mapped_column(Text)
    data_execucao: Mapped[datetime | None] = mapped_column(DateTime)
    responsavel_dm_id: Mapped[int | None] = mapped_column(ForeignKey('users.id'))
    situacao_ato: Mapped[SituacaoAto | None] = mapped_column(Enum(SituacaoAto))
    motivo: Mapped[str | None] = mapped_column(Text)
    ato_vinculado_id: Mapped[int | None] = mapped_column(ForeignKey('requests.id'))
    status_sla: Mapped[SlaStatus] = mapped_column(Enum(SlaStatus), default=SlaStatus.NO_PRAZO)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    responsavel_dm = relationship('User', foreign_keys=[responsavel_dm_id])


class Comment(Base):
    __tablename__ = 'comments'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    request_id: Mapped[int] = mapped_column(ForeignKey('requests.id'), nullable=False)
    author_id: Mapped[int] = mapped_column(ForeignKey('users.id'), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Attachment(Base):
    __tablename__ = 'attachments'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    request_id: Mapped[int] = mapped_column(ForeignKey('requests.id'), nullable=False)
    path: Mapped[str] = mapped_column(String(255), nullable=False)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)


class BillingItem(Base):
    __tablename__ = 'billing_items'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    referencia_solicitacao_id: Mapped[int] = mapped_column(ForeignKey('requests.id'), unique=True)
    numero_processo: Mapped[str] = mapped_column(String(120), nullable=False)
    cliente_final: Mapped[str] = mapped_column(String(120), nullable=False)
    parte_contraria: Mapped[str] = mapped_column(String(120), nullable=False)
    tipo_atividade: Mapped[TipoAtividade] = mapped_column(Enum(TipoAtividade), nullable=False)
    data_execucao: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    valor_unitario: Mapped[float] = mapped_column(Float, nullable=False)
    competencia: Mapped[str] = mapped_column(String(20), nullable=False)
    status_financeiro: Mapped[FinanceStatus] = mapped_column(Enum(FinanceStatus), default=FinanceStatus.A_FATURAR)


class AuditLog(Base):
    __tablename__ = 'audit_logs'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    request_id: Mapped[int] = mapped_column(ForeignKey('requests.id'), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), nullable=False)
    action: Mapped[str] = mapped_column(String(120), nullable=False)
    detail: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
