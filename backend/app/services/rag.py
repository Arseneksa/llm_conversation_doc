from app.core.config import settings
from app.services.chunker import split_text
from app.services.embeddings import get_embedding
from app.services.llm import generate
from app.services.vector_store import search_chunks

CHAT_PROMPT = """Tu es un assistant de lecture documentaire.
Réponds uniquement à partir du contexte fourni.
Si l'information n'est pas dans le document, dis-le clairement.
Réponds en français.
Ajoute à la fin une ligne 'Sources:' suivie des citations utiles parmi celles fournies.

Question:
{question}

Contexte:
{context}
"""

SUMMARY_PROMPTS = {
    "short": "Fais un résumé court, fidèle et clair en français.",
    "detailed": "Fais un résumé détaillé, structuré et fidèle en français.",
    "bullet_points": "Résume le texte sous forme de points clés en français.",
}


def answer_question(document_id: int, question: str):
    query_vector = get_embedding(question)
    results = search_chunks(query_vector, document_id=document_id)
    context = "\n\n".join(
        f"[{result.payload.get('citation')}] {result.payload.get('text', '')}" for result in results
    )
    answer = generate(CHAT_PROMPT.format(question=question, context=context))
    return answer, results


def summarize_text(text: str, mode: str = "short") -> str:
    instruction = SUMMARY_PROMPTS.get(mode, SUMMARY_PROMPTS["short"])
    chunks = split_text(text, chunk_size=6000, overlap=300)
    if len(chunks) <= 1:
        return generate(f"{instruction}\n\nN'invente rien.\n\nTexte:\n{text[:18000]}")

    intermediate_summaries: list[str] = []
    for chunk in chunks:
        prompt = f"{instruction}\n\nN'invente rien. Résume seulement cet extrait.\n\nExtrait:\n{chunk}"
        intermediate_summaries.append(generate(prompt))

    reduced = "\n\n".join(intermediate_summaries)[: settings.summary_reduce_target_chars]
    final_prompt = (
        f"{instruction}\n\nFusionne les résumés partiels ci-dessous en un résultat final cohérent, sans répétition."
        f"\n\nRésumés partiels:\n{reduced}"
    )
    return generate(final_prompt)
