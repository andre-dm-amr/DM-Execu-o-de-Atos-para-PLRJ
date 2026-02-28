'use client';

const API = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

export default function Relatorios() {
  async function openReport(fmt) {
    const token = localStorage.getItem('token');
    const res = await fetch(`${API}/reports/export?competencia=01/2026&formato=${fmt}`, { headers: { Authorization: `Bearer ${token}` } });
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    window.open(url, '_blank');
  }

  return <div><h2>Relatórios</h2><button onClick={()=>openReport('csv')}>Exportar CSV</button> <button onClick={()=>openReport('pdf')}>Exportar PDF</button></div>;
}
