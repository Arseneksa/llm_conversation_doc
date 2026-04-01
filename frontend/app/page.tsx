'use client'

import { useEffect, useState } from 'react'
import AuthPanel from '@/components/AuthPanel'
import ChatPanel from '@/components/ChatPanel'
import DocumentList from '@/components/DocumentList'
import SummaryPanel from '@/components/SummaryPanel'
import UploadForm from '@/components/UploadForm'
import { getDocuments, me } from '@/lib/api'

export default function HomePage() {
  const [ready, setReady] = useState(false)
  const [user, setUser] = useState<any>(null)
  const [documents, setDocuments] = useState<any[]>([])
  const [selected, setSelected] = useState<any | null>(null)

  async function refresh() {
    try {
      const currentUser = await me()
      setUser(currentUser)
      const docs = await getDocuments()
      setDocuments(docs)
      if (selected) {
        const updated = docs.find((doc: any) => doc.id === selected.id)
        if (updated) setSelected(updated)
      }
    } catch {
      setUser(null)
      setDocuments([])
      setSelected(null)
    } finally {
      setReady(true)
    }
  }

  useEffect(() => {
    refresh()
  }, [])

  if (!ready) return <main className="mx-auto max-w-6xl p-8">Chargement…</main>

  return (
    <main className="mx-auto max-w-6xl space-y-8 p-8">
      <section className="space-y-3">
        <h1 className="text-4xl font-bold">Offline Doc Chat V2</h1>
        <p className="max-w-4xl text-slate-300">
          Version plus proche de la prod avec authentification JWT, PostgreSQL, worker Celery, Redis, citations page par page, OCR et résumé map-reduce pour gros documents.
        </p>
      </section>

      {!user ? (
        <AuthPanel onAuth={refresh} />
      ) : (
        <>
          <div className="flex items-center justify-between rounded-2xl border border-slate-800 bg-slate-900 p-4">
            <div>
              <div className="font-semibold">{user.full_name || user.email}</div>
              <div className="text-sm text-slate-400">{user.email}</div>
            </div>
            <button onClick={() => { localStorage.removeItem('token'); refresh() }}>Se déconnecter</button>
          </div>

          <UploadForm onDone={refresh} />

          <section className="grid gap-6 lg:grid-cols-[380px,1fr]">
            <div className="space-y-4">
              <h2 className="text-2xl font-semibold">Documents</h2>
              <DocumentList documents={documents} onSelect={setSelected} />
            </div>

            <div className="space-y-6">
              {selected ? (
                <>
                  <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
                    <h2 className="text-2xl font-semibold">{selected.title}</h2>
                    <p className="mt-2 text-sm text-slate-400">
                      Statut: {selected.status} · OCR: {selected.ocr_used ? 'oui' : 'non'} · Extraction: {selected.extraction_method || '—'}
                    </p>
                  </div>
                  <SummaryPanel documentId={selected.id} />
                  <ChatPanel documentId={selected.id} />
                </>
              ) : (
                <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6 text-slate-400">
                  Sélectionne un document pour voir le résumé et discuter avec lui.
                </div>
              )}
            </div>
          </section>
        </>
      )}
    </main>
  )
}
