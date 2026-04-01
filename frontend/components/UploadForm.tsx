'use client'

import { useState } from 'react'
import { importUrl, uploadDocument } from '@/lib/api'

export default function UploadForm({ onDone }: { onDone: () => void }) {
  const [url, setUrl] = useState('')
  const [status, setStatus] = useState('')

  async function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0]
    if (!file) return
    setStatus('Envoi et mise en file…')
    try {
      await uploadDocument(file)
      setStatus('Document envoyé. Traitement asynchrone lancé.')
      onDone()
    } catch (err: any) {
      setStatus(err.message || 'Erreur')
    }
  }

  async function handleImportUrl(e: React.FormEvent) {
    e.preventDefault()
    if (!url) return
    setStatus('Import URL en file d’attente…')
    try {
      await importUrl(url)
      setStatus('URL envoyée. Traitement asynchrone lancé.')
      setUrl('')
      onDone()
    } catch (err: any) {
      setStatus(err.message || 'Erreur')
    }
  }

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
      <h3 className="text-xl font-semibold">Importer</h3>
      <div className="mt-4 grid gap-6 md:grid-cols-2">
        <label className="block rounded-xl border border-dashed border-slate-700 p-4">
          <span className="mb-2 block text-sm text-slate-400">Fichier local</span>
          <input type="file" onChange={handleFileChange} className="w-full border-0 bg-transparent p-0" />
        </label>
        <form onSubmit={handleImportUrl} className="space-y-2">
          <div className="text-sm text-slate-400">URL</div>
          <input value={url} onChange={(e) => setUrl(e.target.value)} className="w-full" placeholder="https://..." />
          <button type="submit">Importer l’URL</button>
        </form>
      </div>
      {status && <p className="mt-3 text-sm text-slate-300">{status}</p>}
    </div>
  )
}
