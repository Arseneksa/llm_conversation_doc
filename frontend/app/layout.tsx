import './globals.css'
import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Offline Doc Chat V2',
  description: 'Chat et résumé de documents avec LLM offline',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="fr">
      <body>{children}</body>
    </html>
  )
}
