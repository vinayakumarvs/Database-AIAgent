import os
import streamlit as st
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from langchain_openai import ChatOpenAI 
import urllib.parse  
from sqlalchemy import create_engine
from dotenv import load_dotenv
load_dotenv()


st.set_page_config(page_title="SQL AI Agent", page_icon="🤖")
st.header("Chat with your Chinook Database")



# DB Connection with Safe Password Handling
# 1. Import urllib.parse to handle special characters in the password
raw_password = os.getenv("DB_PASSWORD")
safe_password = urllib.parse.quote_plus(raw_password)

# 2. Create the URI using the safe password
pg_uri = f"postgresql+psycopg2://postgres:{safe_password}@localhost:5432/chinook"

# 3. Pass this to LangChain
db = SQLDatabase.from_uri(pg_uri)

# 4. Setup AI (Using GPT-4o or Gemini)
llm = ChatOpenAI(model="gpt-4o", temperature=0) 
agent_executor = create_sql_agent(llm, db=db, agent_type="openai-tools", verbose=True)

# 5. Chat Interface
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask me about the music store..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        # The agent queries the DB and generates the answer
        response = agent_executor.invoke({"input": prompt})
        answer = response["output"]
        st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})