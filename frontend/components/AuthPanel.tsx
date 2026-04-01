'use client'

import { useState } from 'react'
import { login, register } from '@/lib/api'

export default function AuthPanel({ onAuth }: { onAuth: () => void }) {
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [fullName, setFullName] = useState('')
  const [error, setError] = useState('')

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setError('')
    try {
      if (mode === 'register') {
        await register(email, password, fullName)
      }
      const result = await login(email, password)
      localStorage.setItem('token', result.access_token)
      onAuth()
    } catch (err: any) {
      setError(err.message || 'Erreur')
    }
  }

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6 shadow-xl">
      <h2 className="text-2xl font-semibold">Connexion</h2>
      <p className="mt-2 text-sm text-slate-400">Crée un compte puis connecte-toi pour indexer tes documents.</p>
      <form onSubmit={handleSubmit} className="mt-4 space-y-3">
        {mode === 'register' && (
          <input placeholder="Nom complet" value={fullName} onChange={(e) => setFullName(e.target.value)} className="w-full" />
        )}
        <input placeholder="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} className="w-full" />
        <input placeholder="Mot de passe" type="password" value={password} onChange={(e) => setPassword(e.target.value)} className="w-full" />
        {error && <p className="text-sm text-rose-400">{error}</p>}
        <button type="submit">{mode === 'login' ? 'Se connecter' : 'Créer un compte'}</button>
      </form>
      <button className="mt-3 bg-transparent px-0 text-sm text-slate-300" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>
        {mode === 'login' ? 'Créer un compte' : 'J’ai déjà un compte'}
      </button>
    </div>
  )
}
