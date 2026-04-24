from __future__ import annotations

import os

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from src.prompts import SYSTEM_PROMPT
from src.rag_pipeline import ManualRAGPipeline


class NobreakChatbot:
    def __init__(self, data_path: str) -> None:
        self.rag_pipeline = ManualRAGPipeline(data_path)
        self.model = ChatOpenAI(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            temperature=0,
        )

    def answer(self, question: str) -> dict[str, list[str] | str]:
        retrieval = self.rag_pipeline.retrieve(question)
        if not retrieval.documents or not retrieval.sufficient_context:
            return {
                "answer": (
                    "Nao encontrei dados suficientes no manual carregado para responder com seguranca. "
                    "Atualize o CSV com os dados reais dos capitulos 5.3, 5.4 e 5.5."
                ),
                "sources": [],
            }

        context = "\n\n".join(document.page_content for document in retrieval.documents)
        prompt = (
            f"Pergunta do usuario:\n{question}\n\n"
            f"Contexto recuperado do manual/CSV:\n{context}\n\n"
            "Monte uma resposta objetiva, tecnica e segura."
        )

        response = self.model.invoke(
            [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=prompt),
            ]
        )
        return {
            "answer": response.content,
            "sources": self._format_sources(retrieval.documents),
        }

    def _format_sources(self, documents: list) -> list[str]:
        sources = []
        for doc in documents:
            item_id = doc.metadata.get("id", "sem-id")
            chapter = doc.metadata.get("capitulo_manual", "capitulo-nao-informado")
            sources.append(f"{item_id} ({chapter})")
        return list(dict.fromkeys(sources))
