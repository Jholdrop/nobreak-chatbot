from __future__ import annotations

from dataclasses import dataclass

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings

from src.data_loader import load_alarm_data


@dataclass
class RetrievalResult:
    documents: list[Document]
    sufficient_context: bool


class ManualRAGPipeline:
    def __init__(self, csv_path: str, k: int = 4) -> None:
        self.csv_path = csv_path
        self.k = k
        self.dataframe = load_alarm_data(csv_path)
        self.documents = self._build_documents()
        self.vectorstore = self._build_vectorstore()

    def _build_documents(self) -> list[Document]:
        documents: list[Document] = []
        for row in self.dataframe.to_dict(orient="records"):
            content = (
                f"ID: {row['id']}\n"
                f"Categoria: {row['categoria']}\n"
                f"Codigo: {row['codigo_alarme']}\n"
                f"Mensagem: {row['mensagem']}\n"
                f"Descricao: {row['descricao']}\n"
                f"Causa provavel: {row['causa_provavel']}\n"
                f"Solucao: {row['solucao']}\n"
                f"Capitulo: {row['capitulo_manual']}"
            )
            documents.append(
                Document(
                    page_content=content,
                    metadata={
                        "id": row["id"],
                        "categoria": row["categoria"],
                        "codigo_alarme": row["codigo_alarme"],
                        "mensagem": row["mensagem"],
                        "capitulo_manual": row["capitulo_manual"],
                    },
                )
            )
        return documents

    def _build_vectorstore(self) -> FAISS:
        embeddings = OpenAIEmbeddings()
        return FAISS.from_documents(self.documents, embeddings)

    def retrieve(self, question: str) -> RetrievalResult:
        retriever = self.vectorstore.as_retriever(search_kwargs={"k": self.k})
        documents = retriever.invoke(question)
        sufficient_context = any(self._document_matches_question(doc, question) for doc in documents)
        return RetrievalResult(documents=documents, sufficient_context=sufficient_context)

    def _document_matches_question(self, doc: Document, question: str) -> bool:
        question_terms = {token.strip(".,:;!?").lower() for token in question.split() if len(token) > 2}
        haystack = f"{doc.page_content} {' '.join(str(value) for value in doc.metadata.values())}".lower()
        overlap = sum(1 for term in question_terms if term in haystack)
        return overlap >= 1
