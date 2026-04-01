'use client'

export default function DocumentList({ documents, onSelect }: { documents: any[]; onSelect: (doc: any) => void }) {
  if (!documents.length) return <p className="text-slate-400">Aucun document.</p>
  return (
    <div className="grid gap-3">
      {documents.map((doc) => (
        <button
          key={doc.id}
          onClick={() => onSelect(doc)}
          className="rounded-2xl border border-slate-800 bg-slate-900 p-4 text-left text-slate-100"
        >
          <div className="flex items-center justify-between gap-3">
            <div>
              <h4 className="font-semibold">{doc.title}</h4>
              <p className="text-sm text-slate-400">{doc.source_type} · {doc.status}</p>
            </div>
            <div className="text-right text-xs text-slate-400">
              <div>{doc.page_count || 0} page(s)</div>
              <div>{doc.extraction_method || '—'}</div>
            </div>
          </div>
        </button>
      ))}
    </div>
  )
}
