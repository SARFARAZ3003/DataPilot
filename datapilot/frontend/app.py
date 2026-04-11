import streamlit as st
import requests

st.set_page_config(page_title="DataPilot AI Interface", page_icon="🤖", layout="wide")

st.title("DataPilot 🤖")
st.subheader("Multi-Agent Autonomous Analytics Platform")

# ---------------------------------------------------------
# Sidebar Dataset Configuration
# ---------------------------------------------------------
with st.sidebar:
    st.header("🗄️ Dataset Connection")
    st.write("Bind a dataset to your DataPilot session so the AI can build a dynamic Semantic layer.")
    
    conn_type = st.radio("Connection Type", ["CSV Upload", "Database URI"])
    
    if conn_type == "CSV Upload":
        uploaded_file = st.file_uploader("Upload CSV", type=["csv"])
        table_name = st.text_input("Table Logical Name", value="dataset")
        
        if st.button("Upload & Profile"):
            if uploaded_file is not None:
                with st.spinner(f"Profiling {uploaded_file.name}..."):
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "text/csv")}
                    res = requests.post("http://127.0.0.1:8000/dataset/upload", files=files, data={"table_name": table_name})
                    
                    if res.status_code == 200:
                        data = res.json()
                        st.success(f"✅ {data['message']}")
                        st.metric("Detected Columns", data.get("columns_detected", 0))
                        st.metric("Auto Metrics", data.get("metrics_detected", 0))
                    else:
                        st.error(f"Failed: {res.text}")
            else:
                st.warning("Please select a file.")
                
    else:
        db_uri = st.text_input("Database URI", placeholder="postgresql://user:pass@localhost:5432/db")
        if st.button("Connect & Profile"):
            if db_uri:
                with st.spinner("Connecting and profiling..."):
                    res = requests.post("http://127.0.0.1:8000/dataset/connect", json={"connection_string": db_uri})
                    if res.status_code == 200:
                        st.success("✅ Successfully connected and profiled database!")
                    else:
                        st.error(f"Failed: {res.text}")
            else:
                st.warning("Enter a connection string.")

# ---------------------------------------------------------
# Chat Interface
# ---------------------------------------------------------

col1, col2 = st.columns([0.8, 0.2])
with col1:
    pass # spacer
with col2:
    if st.button("🗑️ Clear Chat"):
        st.session_state["messages"] = [
            {"role": "assistant", "content": "Welcome to DataPilot! Please connect a datastore via the sidebar, then ask me anything."}
        ]
        st.rerun()

if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {"role": "assistant", "content": "Welcome to DataPilot! Please connect a datastore via the sidebar, then ask me anything."}
    ]

for msg in st.session_state["messages"]:
    if msg["role"] == "user":
        st.chat_message("user", avatar="👤").write(msg["content"])
    else:
        st.chat_message("assistant", avatar="🤖").write(msg["content"])

user_query = st.chat_input("E.g., Compare this month's revenue against last month.")

if user_query:
    st.session_state.messages.append({"role": "user", "content": user_query})
    st.chat_message("user", avatar="👤").write(user_query)
    
    with st.spinner("Processing... Delegating your analytical question to the CrewAI specialized agents. This may take up to a minute..."):
        try:
            # Send history, skip the first system welcome message natively to conserve context window
            history_payload = st.session_state.messages[1:-1]
            
            payload = {
                "query": user_query,
                "history": history_payload
            }
            res = requests.post("http://127.0.0.1:8000/query/", json=payload, timeout=None)
            
            if res.status_code == 200:
                final_answer = res.json().get("result", "No result returned.")
                st.session_state.messages.append({"role": "assistant", "content": final_answer})
                st.chat_message("assistant", avatar="🤖").write(final_answer)
                st.balloons()
            else:
                error_txt = f"Error evaluating request: {res.status_code} - {res.text}"
                st.error(error_txt)
                
        except requests.exceptions.RequestException as e:
            st.error(f"Failed connecting to DataPilot Backend API: {str(e)}. Ensure FastAPI is running on port 8000 (uvicorn api.main:app)")
