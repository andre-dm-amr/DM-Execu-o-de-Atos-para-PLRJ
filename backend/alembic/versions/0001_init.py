"""init

Revision ID: 0001_init
Revises: 
Create Date: 2026-02-28
"""

from alembic import op
import sqlalchemy as sa


revision = '0001_init'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    user_role = sa.Enum('DM', 'PLRJ', name='userrole')
    pipe_phase = sa.Enum('EM_EXECUCAO', 'CONCLUIDO', 'REDESIGNADO', 'CANCELADO', 'DUPLICADO', name='pipephase')
    origem = sa.Enum('PLRJ', 'DM', name='origem')
    tipo_atividade = sa.Enum('PROTOCOLO', 'AUDIENCIA_PRESENCIAL', 'AUDIENCIA_VIRTUAL', 'COPIA', name='tipoatividade')
    situacao_ato = sa.Enum('EXECUTADO', 'REDESIGNADO', 'CANCELADO', 'DUPLICADO', name='situacaoato')
    sla_status = sa.Enum('NO_PRAZO', 'EM_ATRASO', 'CONCLUIDO_NO_PRAZO', 'CONCLUIDO_COM_ATRASO', name='slastatus')
    finance_status = sa.Enum('A_FATURAR', 'FATURADO', 'PAGO', 'NAO_FATURAVEL', name='financestatus')

    bind = op.get_bind()
    user_role.create(bind)
    pipe_phase.create(bind)
    origem.create(bind)
    tipo_atividade.create(bind)
    situacao_ato.create(bind)
    sla_status.create(bind)
    finance_status.create(bind)

    op.create_table('users',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=120), nullable=False),
        sa.Column('email', sa.String(length=120), nullable=False, unique=True),
        sa.Column('password_hash', sa.String(length=255), nullable=False),
        sa.Column('role', user_role, nullable=False),
    )
    op.create_table('requests',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('fase', pipe_phase, nullable=False),
        sa.Column('origem', origem, nullable=False),
        sa.Column('numero_processo', sa.String(length=120), nullable=False),
        sa.Column('cliente_final', sa.String(length=120), nullable=False),
        sa.Column('parte_contraria', sa.String(length=120), nullable=False),
        sa.Column('tipo_atividade', tipo_atividade, nullable=False),
        sa.Column('data_limite_solicitada', sa.DateTime(), nullable=False),
        sa.Column('data_limite_aprovada', sa.DateTime(), nullable=False),
        sa.Column('motivo_ajuste_prazo', sa.Text(), nullable=True),
        sa.Column('data_execucao', sa.DateTime(), nullable=True),
        sa.Column('responsavel_dm_id', sa.Integer(), sa.ForeignKey('users.id')),
        sa.Column('situacao_ato', situacao_ato, nullable=True),
        sa.Column('motivo', sa.Text(), nullable=True),
        sa.Column('ato_vinculado_id', sa.Integer(), sa.ForeignKey('requests.id')),
        sa.Column('status_sla', sla_status, nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
    )
    op.create_table('comments',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('request_id', sa.Integer(), sa.ForeignKey('requests.id'), nullable=False),
        sa.Column('author_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('body', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
    )
    op.create_table('attachments',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('request_id', sa.Integer(), sa.ForeignKey('requests.id'), nullable=False),
        sa.Column('path', sa.String(length=255), nullable=False),
        sa.Column('filename', sa.String(length=255), nullable=False),
    )
    op.create_table('billing_items',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('referencia_solicitacao_id', sa.Integer(), sa.ForeignKey('requests.id'), unique=True),
        sa.Column('numero_processo', sa.String(length=120), nullable=False),
        sa.Column('cliente_final', sa.String(length=120), nullable=False),
        sa.Column('parte_contraria', sa.String(length=120), nullable=False),
        sa.Column('tipo_atividade', tipo_atividade, nullable=False),
        sa.Column('data_execucao', sa.DateTime(), nullable=False),
        sa.Column('valor_unitario', sa.Float(), nullable=False),
        sa.Column('competencia', sa.String(length=20), nullable=False),
        sa.Column('status_financeiro', finance_status, nullable=False),
    )
    op.create_table('audit_logs',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('request_id', sa.Integer(), sa.ForeignKey('requests.id'), nullable=False),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('action', sa.String(length=120), nullable=False),
        sa.Column('detail', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table('audit_logs')
    op.drop_table('billing_items')
    op.drop_table('attachments')
    op.drop_table('comments')
    op.drop_table('requests')
    op.drop_table('users')
