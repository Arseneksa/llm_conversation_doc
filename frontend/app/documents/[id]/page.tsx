'use client'

import { useEffect, useState } from 'react'
import ChatPanel from '@/components/ChatPanel'
import SummaryPanel from '@/components/SummaryPanel'
import { getDocument } from '@/lib/api'

export default function DocumentPage({ params }: { params: { id: string } }) {
  const [document, setDocument] = useState<any | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    getDocument(params.id).then(setDocument).catch((e) => setError(e.message))
  }, [params.id])

  if (error) {
    return <div className="rounded-2xl bg-slate-900 p-6 text-red-400">{error}</div>
  }

  if (!document) {
    return <div className="rounded-2xl bg-slate-900 p-6">Chargement...</div>
  }

  return (
    <div className="space-y-6">
      <div className="rounded-2xl bg-slate-900 p-6 shadow-lg">
        <h1 className="text-3xl font-bold">{document.title}</h1>
        <div className="mt-3 grid gap-2 text-sm text-slate-300 md:grid-cols-2">
          <p><strong>Statut:</strong> {document.status}</p>
          <p><strong>Source:</strong> {document.source_type}</p>
          <p><strong>Méthode d'extraction:</strong> {document.extraction_method || 'n/a'}</p>
          <p><strong>OCR:</strong> {document.ocr_used ? 'oui' : 'non'}</p>
        </div>
      </div>

      <SummaryPanel documentId={params.id} />
      <ChatPanel documentId={params.id} />
    </div>
  )
}
