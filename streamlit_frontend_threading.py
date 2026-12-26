import streamlit as st
from langgraph_backend import chatbot
from langchain_core.messages import HumanMessage
import uuid

# ############### utility functions #############

def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    st.session_state['message_history'] = []

# st.session_state -> dict -> untill page manually refresh

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

############ Sidebar UI ##################

st.sidebar.title('LangGraph Chatbot')

if st.sidebar.button('New Chat'):
    reset_chat()

st.sidebar.header('My Conversations')

st.sidebar.text(st.session_state['thread_id'])

################ Main UI #################
# loading the conversation history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input = st.chat_input("Type here")

if user_input:

    # current user msg
    st.session_state['message_history'].append({'role':'user','content':user_input})
    with st.chat_message('user'):
        st.text(user_input)

    
    config = {"configurable":{"thread_id":"1"}}
    response = chatbot.invoke({'messages':[HumanMessage(content=user_input)]},config=config)
    ai_message = response['messages'][-1].text
    # .text LangChain ki BaseMessage class ke andar bani hui ek built-in @property hai. Jo if/else check aap khud likhne ki baat kar rahe hain, LangChain ne wahi logic .text ke andar pehle se likh kar de diya hai.
    # current ai msg
    st.session_state['message_history'].append({'role':'assistant','content':ai_message})
    with st.chat_message('assistant'):
        st.text(ai_message)
    


