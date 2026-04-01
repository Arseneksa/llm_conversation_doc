'use client'

import { useState } from 'react'
import { summarizeDocument } from '@/lib/api'

export default function SummaryPanel({ documentId }: { documentId: number }) {
  const [mode, setMode] = useState('short')
  const [summary, setSummary] = useState('')

  async function handleClick() {
    const result = await summarizeDocument(documentId, mode)
    setSummary(result.summary)
  }

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
      <h3 className="text-xl font-semibold">Résumé</h3>
      <div className="mt-3 flex gap-3">
        <select value={mode} onChange={(e) => setMode(e.target.value)}>
          <option value="short">Court</option>
          <option value="detailed">Détaillé</option>
          <option value="bullet_points">Points clés</option>
        </select>
        <button onClick={handleClick}>Générer</button>
      </div>
      {summary && <div className="mt-4 whitespace-pre-wrap text-slate-200">{summary}</div>}
    </div>
  )
}
