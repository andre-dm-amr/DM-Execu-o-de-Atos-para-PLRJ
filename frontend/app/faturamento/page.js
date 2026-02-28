'use client';
import { useEffect, useState } from 'react';

const API = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

export default function Faturamento() {
  const [items, setItems] = useState([]);
  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) return;
    fetch(`${API}/billing`, { headers: { Authorization: `Bearer ${token}` } }).then(r => r.json()).then(setItems);
  }, []);

  return (
    <div>
      <h2>Pipe 2 - Faturamento Interno (somente DM)</h2>
      <ul>{items.map(i => <li key={i.id}>{i.numero_processo} - {i.tipo_atividade} - R$ {i.valor_unitario} ({i.status_financeiro})</li>)}</ul>
    </div>
  );
}
