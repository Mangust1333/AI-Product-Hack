import os
import secrets

import dotenv
import streamlit as st

import actions
from variables_task import task, task1

dotenv.load_dotenv('./.env')


# Assign a Session ID
if "session_id" not in st.session_state:
    st.session_state["session_id"] = secrets.token_hex(8)
    

# ----- SIDE BAR -----
with st.sidebar:
    
    st.title("Ollama Chat")
    st.markdown(
        """
        [Ollama](https://github.com/ollama/ollama) is a runtime & API server that helps users to
        run LLMs in the [GGUF](https://huggingface.co/docs/hub/gguf) format using
        [llama.cpp](https://github.com/ggerganov/llama.cpp).
        
        The list of all supported models offered by Ollama can be found at the
        [Model Library](https://ollama.com/library)
        """
    )

    host = st.text_input(
        label = 'Server URL',
        key = 'HOST',
        placeholder = 'http://localhost:11434',
        value = os.getenv('OLLAMA_HOST')
    )
    
    model = st.text_input(
        label = 'Model',
        key = 'MODEL',
        placeholder = 'llama3',
        value = os.getenv('OLLAMA_MODEL')
    )
    
    temperature = st.slider(
        label = 'Temperature',
        key = 'TEMPERATURE',
        min_value = 0.0,
        max_value = 0.9,
        step = 0.1,
        value = 0.0
    )
 
    connect, clear = st.columns(2)
    
    with connect:
        _connect = st.button(
            label = 'Connect',
            key = 'connect',
            on_click = actions.check_server,
            use_container_width = True
        )
            
    with clear:
        _clear = st.button(
            label = 'Clear',
            key = 'clear',
            on_click = actions.clear_chat_history,
            use_container_width = True
        )


# ___main page__
st.title('Chatbot')
st.markdown(f"You can start your Conversation with: `{st.session_state.get('MODEL')}`")

# Покажи историю сообщений (если есть)
for message in st.session_state.get('langchain_messages', []):
    with st.chat_message("human" if message.type == "human" else "assistant"):
        st.markdown(message.content, unsafe_allow_html=True)

# Покажи внутренний user_input (только один раз, если он есть и ещё не показан)
if st.session_state.get('current_llm_input') and not st.session_state.get('input_displayed'):
    with st.chat_message("human"):
        st.markdown("**Внутренний ввод для LLM (автоматически сгенерирован):**")
        st.markdown(st.session_state['current_llm_input'], unsafe_allow_html=True)
    st.session_state['input_displayed'] = True  # Отмечаем, что показали

# Покажи процесс генерации (если идёт)
if st.session_state.get('generating'):
    with st.chat_message("assistant"):
        message_container = st.empty()
        full_response = ""
        chain = actions.build_chain(
            url=st.session_state.get('HOST'),
            model=st.session_state.get('MODEL'),
            temperature=st.session_state.get('TEMPERATURE')
        )
        if chain:
            try:
                from transformers import AutoTokenizer
                
                tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Coder-32B")
                tokens = tokenizer(st.session_state['current_llm_input'])
                print("Длина ввода:", len(tokens.input_ids), "токенов")
                input_data = {
                    "task": "",  # или достань из st.session_state
                    "input": st.session_state['current_llm_input'] + """
                    Верни **только JSON**, строго в этом формате:
                    ***Например: ***

```json
{
  "filename.css": [
    {
      "номер строки": 42,
      "Комментарий": "<комментарий >"
    }
  ],
    "dark.css": [
    {
      "номер строки": 24,
      "Комментарий": "  Общую стилизацию нужно описать единожды для .page для сокращения дублирования однотипных правил"
    }
  ],
  "index.html": [
    {
      "номер строки": 15,
      "Комментарий": "Отсутствует alt у изображения логотипа"
    }
  ]
}
                    """ 
                }
                for chunk in chain.stream(
                    input_data,
                    config={'configurable': {'session_id': st.session_state.get('session_id')}}
                ):
                    full_response += chunk
                    message_container.markdown(full_response + "▌")
                message_container.markdown(full_response)

                # ✅ Сохраняем результат
                st.session_state['last_assistant_response'] = full_response
                st.session_state['generating'] = False

            except Exception as e:
                st.error(f"Ошибка генерации: {e}")
                st.session_state['last_assistant_response'] = "Ошибка генерации."
                st.session_state['generating'] = False
        else:
            st.session_state['generating'] = False

# Покажи ответ, если уже сгенерирован и не показывался
elif st.session_state.get('last_assistant_response'):
    with st.chat_message("assistant"):
        st.markdown(st.session_state['last_assistant_response'], unsafe_allow_html=True)

user_input = st.chat_input("Введите запрос", key='user_input', on_submit=actions.get_response)