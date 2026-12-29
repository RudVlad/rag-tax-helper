"""Czat w Streamlit. Uruchomienie: streamlit run frontend/app.py"""

import uuid

import streamlit as st
from dotenv import load_dotenv

from frontend.api_client import BackendError, send_message

MODE_LABELS = {"general": "Pytania o PIT", "pit37": "Pomocnik PIT-37"}
EXAMPLE_QUESTIONS = [
    "Czy przysługuje mi ulga na dziecko?",
    "Do kiedy trzeba złożyć PIT-37?",
    "Pomóż mi wypełnić PIT-37",
]


def start_conversation() -> None:
    """Czyści czat. Nowe `session_id` sprawia, że backend też zaczyna od zera."""
    st.session_state.session_id = str(uuid.uuid4())
    st.session_state.messages = []
    st.session_state.mode = "general"


def add_question(text: str) -> None:
    st.session_state.messages.append({"role": "user", "content": text})


def show_message(message: dict) -> None:
    with st.chat_message(message["role"]):
        if message.get("is_error"):
            st.error(message["content"])
        else:
            st.markdown(message["content"])
        if message.get("sources"):
            with st.expander(f"Źródła ({len(message['sources'])})"):
                for source in message["sources"]:
                    st.markdown(
                        f"- [{source.title}]({source.url}), rok podatkowy {source.tax_year}"
                    )


def fetch_answer(question: str) -> None:
    """Pyta backend i dopisuje do historii odpowiedź albo komunikat o błędzie."""
    try:
        response = send_message(st.session_state.session_id, question)
    except BackendError as error:
        st.session_state.messages.append(
            {"role": "assistant", "content": str(error), "is_error": True}
        )
        return
    st.session_state.messages.append(
        {"role": "assistant", "content": response.answer, "sources": response.sources}
    )
    st.session_state.mode = response.mode


load_dotenv()
st.set_page_config(page_title="Asystent PIT", page_icon="🧾")

if "session_id" not in st.session_state:
    start_conversation()

with st.sidebar:
    st.subheader("Tryb rozmowy")
    st.markdown(f"**{MODE_LABELS[st.session_state.mode]}**")
    if st.session_state.mode == "pit37":
        st.caption("Aby wrócić do zwykłych pytań, napisz o tym w czacie.")
    st.button("Nowa rozmowa", on_click=start_conversation, width="stretch")
    st.caption("Nie wpisuj numeru PESEL, nazwiska ani adresu.")

st.title("Asystent PIT")
st.caption(
    "Odpowiedzi o podatku PIT ze wskazaniem źródeł. Obliczenia tylko dla PIT-37. "
    "To nie jest porada podatkowa."
)

if question := st.chat_input("Zadaj pytanie o PIT"):
    add_question(question)

if not st.session_state.messages:
    st.markdown("Możesz zacząć od jednego z pytań:")
    for example in EXAMPLE_QUESTIONS:
        st.button(example, on_click=add_question, args=(example,))

for message in st.session_state.messages:
    show_message(message)

# Ostatnia wiadomość od użytkownika oznacza pytanie, na które nie ma jeszcze odpowiedzi.
if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
    with st.chat_message("assistant"), st.spinner("Szukam odpowiedzi..."):
        fetch_answer(st.session_state.messages[-1]["content"])
    st.rerun()  # odświeża też tryb w panelu bocznym
