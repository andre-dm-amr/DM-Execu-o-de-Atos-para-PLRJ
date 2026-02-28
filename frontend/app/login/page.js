'use client';
import { useState } from 'react';

const API = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

export default function LoginPage() {
  const [email, setEmail] = useState('dm@local.dev');
  const [password, setPassword] = useState('123456');
  const [msg, setMsg] = useState('');

  async function submit(e) {
    e.preventDefault();
    const res = await fetch(`${API}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });
    const data = await res.json();
    if (res.ok) {
      localStorage.setItem('token', data.access_token);
      setMsg('Login ok');
    } else {
      setMsg(data.detail || 'Erro');
    }
  }

  return <form onSubmit={submit}><h2>Login</h2><input value={email} onChange={(e)=>setEmail(e.target.value)} /><input type="password" value={password} onChange={(e)=>setPassword(e.target.value)} /><button>Entrar</button><p>{msg}</p></form>;
}
