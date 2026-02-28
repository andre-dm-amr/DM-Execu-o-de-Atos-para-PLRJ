'use client';
import { useEffect, useState } from 'react';
import RequestsTable from '../../components/RequestsTable';
import KanbanSimple from '../../components/KanbanSimple';

const API = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

export default function Solicitacoes() {
  const [items, setItems] = useState([]);
  const [role, setRole] = useState('PLRJ');

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) return;
    fetch(`${API}/auth/me`, { headers: { Authorization: `Bearer ${token}` } }).then(r => r.json()).then(u => setRole(u.role));
    fetch(`${API}/requests`, { headers: { Authorization: `Bearer ${token}` } }).then(r => r.json()).then(setItems);
  }, []);

  return <div><h2>Pipe 1 - Solicitações</h2><RequestsTable items={items} role={role} /><KanbanSimple items={items} /></div>;
}
