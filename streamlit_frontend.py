import streamlit as st
from langgraph_backend import chatbot
from langchain_core.messages import HumanMessage

# st.session_state -> dict -> untill page manually refresh

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []


# loading the conversation history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input = st.chat_input("Type here")

# seedha checkpointer se bhi messages utha sakte hain, st.session_state['message_history'] lagana strictly zaroori nahi hai.
# Phir bhi aksar st.session_state alag se isliye use kiya jaata hai:
# Har rerun pe DB call bachane ke liye: Streamlit har input ya button click pe poori script dobara run karta hai. Abhi InMemorySaver hai toh fast hai, par jab aage SQLite ya Postgres checkpointer lagayenge, toh har rerun pe database query karne se behtar hai ki UI ke liye local cache (session_state) use ho.   
# UI aur Backend ko alag rakhne ke liye: Abhi graph simple hai, par jab aage isme SystemMessage ya ToolMessage aayenge, toh checkpointer sab save karega. session_state mein sirf wahi clean messages rakhe jaate hain jo screen pe dikhane hain.
# Page refresh aur multi-threading: st.session_state page refresh hone par reset ho jaata hai, jabki checkpointer mein data bacha rehta hai. Jab aap aage multiple chats (alag-alag thread_id) switch karne ka feature banayenge, tab purani chat load karne ke liye get_state(config) hi kaam aayega.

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
    


