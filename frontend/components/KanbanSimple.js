export default function KanbanSimple({ items = [] }) {
  const phases = ['EM_EXECUCAO', 'CONCLUIDO', 'REDESIGNADO', 'CANCELADO', 'DUPLICADO'];
  return (
    <div style={{ display: 'flex', gap: 12, marginTop: 20 }}>
      {phases.map((p) => (
        <div key={p} style={{ border: '1px solid #ddd', borderRadius: 6, padding: 8, width: 220 }}>
          <strong>{p}</strong>
          {items.filter((i) => i.fase === p).map((i) => (
            <div key={i.id} style={{ background: '#f5f5f5', marginTop: 8, padding: 8 }}>
              #{i.id} {i.numero_processo}<br />
              SLA: {i.status_sla}
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}
