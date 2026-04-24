from __future__ import annotations

import os

import streamlit as st
from dotenv import load_dotenv

from hardware.led_controller import LEDController
from security.object_recognition import ObjectRecognitionService
from src.chatbot import NobreakChatbot


load_dotenv()

st.set_page_config(
    page_title="Chatbot Nobreak NXR 15-90kVA",
    page_icon="🔧",
    layout="wide",
)


@st.cache_resource
def get_chatbot() -> NobreakChatbot:
    return NobreakChatbot(data_path="data/alarmes_ita2.csv")


@st.cache_resource
def get_security_service() -> ObjectRecognitionService:
    return ObjectRecognitionService(authorized_objects_path="data/objetos_autorizados.csv")


@st.cache_resource
def get_led_controller() -> LEDController:
    return LEDController(
        port=os.getenv("SERIAL_PORT"),
        baudrate=int(os.getenv("SERIAL_BAUDRATE", "9600")),
        simulation=os.getenv("LED_SIMULATION", "true").lower() == "true",
    )


def set_authorization_state(is_authorized: bool, object_id: str | None) -> None:
    st.session_state["authorized"] = is_authorized
    st.session_state["authorized_object_id"] = object_id


def handle_authorization() -> None:
    st.subheader("Controle de Acesso por Objeto")
    object_id = st.text_input(
        "Informe o ID/codigo do objeto autorizado",
        value=st.session_state.get("authorized_object_id", "") or "",
        placeholder="Ex.: OBJ-UPS-001",
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Validar objeto", use_container_width=True):
            service = get_security_service()
            led = get_led_controller()
            result = service.authenticate_by_id(object_id)
            set_authorization_state(result.authorized, object_id if result.authorized else None)
            if result.authorized:
                led.turn_on()
                st.success(result.message)
            else:
                led.turn_off()
                st.error(result.message)

    with col2:
        if st.button("Revogar acesso", use_container_width=True):
            get_led_controller().turn_off()
            set_authorization_state(False, None)
            st.warning("Acesso revogado e LED desligado.")


def render_status() -> None:
    led = get_led_controller()
    authorized = st.session_state.get("authorized", False)
    object_id = st.session_state.get("authorized_object_id")

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Status do objeto", "Autorizado" if authorized else "Bloqueado")
        if object_id:
            st.caption(f"Objeto autenticado: `{object_id}`")
    with col2:
        led_status = "Ligado" if led.is_on else "Desligado"
        indicator = "🟢" if led.is_on else "🔴"
        st.metric("LED de autorizacao", f"{indicator} {led_status}")
        st.caption(led.status_text)


def render_chat() -> None:
    st.subheader("Chatbot Tecnico do Nobreak")
    if not st.session_state.get("authorized", False):
        st.info("Autentique um objeto autorizado para liberar o acesso ao chatbot.")
        return

    if "messages" not in st.session_state:
        st.session_state["messages"] = []

    for entry in st.session_state["messages"]:
        with st.chat_message(entry["role"]):
            st.markdown(entry["content"])
            if entry.get("sources"):
                st.caption("Fontes: " + " | ".join(entry["sources"]))

    question = st.chat_input("Pergunte sobre alarmes, menus ou mensagens do prompt...")
    if not question:
        return

    st.session_state["messages"].append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    chatbot = get_chatbot()
    with st.chat_message("assistant"):
        with st.spinner("Consultando base tecnica..."):
            try:
                result = chatbot.answer(question)
            except Exception as exc:
                result = {
                    "answer": (
                        "Nao foi possivel consultar o chatbot neste momento. "
                        "Verifique `OPENAI_API_KEY`, dependencias instaladas e a integridade dos CSVs. "
                        f"Detalhe tecnico: {exc}"
                    ),
                    "sources": [],
                }
        st.markdown(result["answer"])
        if result["sources"]:
            st.caption("Fontes: " + " | ".join(result["sources"]))

    st.session_state["messages"].append(
        {
            "role": "assistant",
            "content": result["answer"],
            "sources": result["sources"],
        }
    )


def main() -> None:
    st.title("Suporte Tecnico Nobreak NXR 15-90kVA")
    st.write(
        "Assistente com base no manual tecnico ITA2, autenticacao por objeto especifico "
        "e acionamento de LED por serial ou simulacao."
    )

    st.session_state.setdefault("authorized", False)
    st.session_state.setdefault("authorized_object_id", None)

    render_status()
    st.divider()
    handle_authorization()
    st.divider()
    render_chat()


if __name__ == "__main__":
    main()
