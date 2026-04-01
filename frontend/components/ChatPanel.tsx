'use client'

import { useState } from 'react'
import { chatWithDocument } from '@/lib/api'

export default function ChatPanel({ documentId }: { documentId: number }) {
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [sources, setSources] = useState<any[]>([])
  const [conversationId, setConversationId] = useState<number | undefined>()

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    const result = await chatWithDocument(documentId, question, conversationId)
    setConversationId(result.conversation_id)
    setAnswer(result.answer)
    setSources(result.sources || [])
  }

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
      <h3 className="text-xl font-semibold">Discussion documentaire</h3>
      <form onSubmit={handleSubmit} className="mt-4 space-y-3">
        <textarea value={question} onChange={(e) => setQuestion(e.target.value)} rows={4} className="w-full" placeholder="Pose une question sur le document" />
        <button type="submit">Poser la question</button>
      </form>
      {answer && (
        <div className="mt-4 space-y-4">
          <div>
            <h4 className="font-semibold">Réponse</h4>
            <p className="mt-2 whitespace-pre-wrap text-slate-200">{answer}</p>
          </div>
          <div>
            <h4 className="font-semibold">Sources</h4>
            <div className="mt-2 space-y-2">
              {sources.map((source, idx) => (
                <div key={idx} className="rounded-xl border border-slate-800 p-3 text-sm">
                  <div className="mb-1 font-medium text-slate-300">{source.citation}</div>
                  <div className="text-slate-400">{source.text}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
