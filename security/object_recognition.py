from __future__ import annotations

from dataclasses import dataclass

from src.data_loader import load_authorized_objects


@dataclass
class AuthorizationResult:
    authorized: bool
    object_id: str | None
    message: str


class ObjectRecognitionService:
    def __init__(self, authorized_objects_path: str) -> None:
        self.authorized_objects_path = authorized_objects_path
        self.authorized_objects = load_authorized_objects(authorized_objects_path)

    def authenticate_by_id(self, object_id: str) -> AuthorizationResult:
        normalized = object_id.strip().upper()
        if not normalized:
            return AuthorizationResult(
                authorized=False,
                object_id=None,
                message="Informe um identificador de objeto valido para autenticacao.",
            )

        dataframe = self.authorized_objects.copy()
        dataframe["object_id"] = dataframe["object_id"].astype(str).str.upper()
        matches = dataframe[
            (dataframe["object_id"] == normalized) & (dataframe["status"].astype(str).str.lower() == "ativo")
        ]

        if matches.empty:
            return AuthorizationResult(
                authorized=False,
                object_id=None,
                message="Objeto nao autorizado. O acesso ao chatbot foi bloqueado.",
            )

        return AuthorizationResult(
            authorized=True,
            object_id=normalized,
            message="Objeto reconhecido e autorizado. Chatbot liberado.",
        )

    def authenticate_from_camera_frame(self, frame: object) -> AuthorizationResult:
        """Ponto de extensao para futura integracao com OpenCV.

        Nesta versao de demonstracao, a funcao ainda nao processa imagens reais.
        """
        _ = frame
        return AuthorizationResult(
            authorized=False,
            object_id=None,
            message="Reconhecimento por camera ainda nao implementado nesta demonstracao.",
        )
