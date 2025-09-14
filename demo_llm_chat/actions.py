import requests
import streamlit as st
from langchain_community.chat_message_histories import \
    StreamlitChatMessageHistory
from langchain_community.chat_models.ollama import ChatOllama
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts.chat import ChatPromptTemplate
from langchain_core.runnables import RunnableWithMessageHistory
from prompt_qwen import prompt
from utils import build_project_tree_and_read_files

@st.cache_resource
def build_chain(url: str, model: str, temperature: float):
    if any(item is None for item in [url, model, temperature]):
        st.error('Invalid Ollama Parameters') 
    chat_template = prompt
    
    llm = ChatOllama(
        base_url = url,
        model = model,
        temperature = temperature,
        timeout = 600,
        keep_alive = 3600,
        num_ctx=32_000
        # thinking=False
    )
    
   # Создаём цепочку: prompt -> LLM -> парсер
    chain = prompt | llm | StrOutputParser()

    # Оборачиваем в историю сообщений
    memory_chain = RunnableWithMessageHistory(
        chain,
        lambda session_id: StreamlitChatMessageHistory("langchain_messages"),
        input_messages_key="input",        # откуда брать input
        history_messages_key="history",    # где хранить историю
    )
    return memory_chain
    

# В get_response() — только логика генерации, НЕ отрисовка
def get_response():
    chain = build_chain(
        url=st.session_state.get('HOST'),
        model=st.session_state.get('MODEL'),
        temperature=st.session_state.get('TEMPERATURE')
    )

    if chain is None:
        st.error("Chain not built. Check Ollama parameters.")
        return



    # Собираем user_input
    root_path = '../user_input_file/PCR-1629924/slozhno-sosredotochitsya-fd-main'
    tree, files = build_project_tree_and_read_files(root_path)
    sep_files = '\n\n' + '_' * 20 + '\n\n'
    full_user_input = (
        '- Дерево файлов проекта (в виде текста) \n\n' +
        f'<pre>{tree}</pre>' +
        "\n\nПолное содержимое всех файлов\n\n" +
        sep_files.join([f'Содержимое файла: `{file}`:\n```\n{content}\n```' for file, content in files.items()])
    )

    # ✅ Сохраняем, что мы отправили в LLM
    st.session_state['current_llm_input'] = full_user_input
    st.session_state['last_assistant_response'] = None  # Сброс предыдущего ответа
    st.session_state['generating'] = True  # Флаг генерации

def clear_chat_history():
    if st.session_state.get('clear'):
        st.session_state['langchain_messages'] = list()
        
        
def check_server():
    url = st.session_state.get('HOST')
    try:
        response = requests.head(url)
        assert response.status_code == 200
        
    except Exception as e:
        st.error("Unable to connect to Ollama Server")
