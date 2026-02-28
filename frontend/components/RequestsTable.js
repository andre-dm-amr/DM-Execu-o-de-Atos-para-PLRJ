export default function RequestsTable({ items = [], role }) {
  return (
    <table border="1" cellPadding="6" style={{ borderCollapse: 'collapse', width: '100%' }}>
      <thead>
        <tr>
          <th>ID</th><th>Processo</th><th>Cliente</th><th>Tipo</th><th>Fase</th><th>SLA</th>
          {role === 'DM' && <th>Financeiro</th>}
        </tr>
      </thead>
      <tbody>
        {items.map((i) => (
          <tr key={i.id}>
            <td>{i.id}</td><td>{i.numero_processo}</td><td>{i.cliente_final}</td><td>{i.tipo_atividade}</td><td>{i.fase}</td><td>{i.status_sla}</td>
            {role === 'DM' && <td>Visível no Pipe 2</td>}
          </tr>
        ))}
      </tbody>
    </table>
  );
}
