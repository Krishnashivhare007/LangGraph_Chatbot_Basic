import streamlit as st
from langgraph_database_backend import chatbot,retrieve_all_threads
from langchain_core.messages import HumanMessage
import uuid

# ############### utility functions #############

def generate_thread_id():
    thread_id = str(uuid.uuid4())
    return thread_id

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def open_chat(thread_id):
    st.session_state['thread_id'] = thread_id

    state = chatbot.get_state(config={'configurable':{'thread_id':thread_id}})
    messages = state.values.get('messages',[])

    temp_msg = []
    for msg in messages:
        role = 'user' if isinstance(msg, HumanMessage) else 'assistant'
        temp_msg.append({'role':role,'content':msg.text})

    st.session_state['message_history'] = temp_msg

def thread_title(thread_id):
    state = chatbot.get_state(config={'configurable':{'thread_id':thread_id}})
    msg = state.values.get('messages',[])

    if msg:
        return msg[0].text
    else:
        return 'New Chat'

# st.session_state -> dict -> untill page manually refresh

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrieve_all_threads()

add_thread(st.session_state['thread_id'])

############ Sidebar UI ##################

st.sidebar.title('LangGraph Chatbot')

if st.sidebar.button('New Chat'):
    reset_chat()

st.sidebar.header('My Conversations')

for thread_id in st.session_state['chat_threads'][::-1]:
    title = thread_title(thread_id)
    if st.sidebar.button(title,key=thread_id):
        open_chat(thread_id)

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

    
    config = {"configurable":{"thread_id":st.session_state['thread_id']}}
    response = chatbot.invoke({'messages':[HumanMessage(content=user_input)]},config=config)
    ai_message = response['messages'][-1].text
    # .text LangChain ki BaseMessage class ke andar bani hui ek built-in @property hai. Jo if/else check aap khud likhne ki baat kar rahe hain, LangChain ne wahi logic .text ke andar pehle se likh kar de diya hai.
    # current ai msg
    st.session_state['message_history'].append({'role':'assistant','content':ai_message})
    with st.chat_message('assistant'):
        st.text(ai_message)
    


