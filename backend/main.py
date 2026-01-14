import os
import psycopg
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# LangChain Imports
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_postgres import PostgresChatMessageHistory
from langchain_core.output_parsers import StrOutputParser

load_dotenv()
app = FastAPI()

# 1. CORS Setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Config
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
API_KEY = os.getenv("GOOGLE_API_KEY")
# LangChain likes the +psycopg driver explicitly stated
DB_URL = os.getenv("DATABASE_URL").replace("postgresql://", "postgresql+psycopg://")

# 3. Initialize Model
llm = ChatGoogleGenerativeAI(
    model=MODEL_NAME, 
    google_api_key=API_KEY,
    temperature=0.7
)

# 4. Define the Prompt (The AI's personality)
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful AI assistant. Answer the user's questions clearly."),
    MessagesPlaceholder(variable_name="history"), # History is injected here automatically
    ("human", "{question}"),
])

# 5. Create the Chain
chain = prompt | llm | StrOutputParser()

# 6. Memory Wrapper (Connects to Supabase)
def get_chat_history(session_id: str):
    # Fix: Psycopg expects "postgresql://", not "postgresql+psycopg://"
    # We strip the "+psycopg" part just for this specific connection
    clean_url = DB_URL.replace("+psycopg", "")

    return PostgresChatMessageHistory(
        "chat_history", # Table Name
        session_id,     # Session ID
        sync_connection=psycopg.connect(clean_url, autocommit=True)
    )

chain_with_history = RunnableWithMessageHistory(
    chain,
    get_chat_history,
    input_messages_key="question",
    history_messages_key="history",
)

# --- API Endpoints ---

class ChatRequest(BaseModel):
    session_id: str
    message: str

@app.post("/chat")
async def chat_endpoint(req: ChatRequest):
    try:
        # LangChain magic: Fetches history -> Calls AI -> Saves new history
        response = chain_with_history.invoke(
            {"question": req.message},
            config={"configurable": {"session_id": req.session_id}}
        )
        return {"response": response}
    except Exception as e:
        print(f"Error: {e}")
        return {"response": f"Error: {str(e)}"}

@app.get("/sessions")
def get_sessions():
    """Fetch unique session IDs (Manual SQL is faster for lists)"""
    try:
        # Remove +psycopg for standard connection
        conn = psycopg.connect(os.getenv("DATABASE_URL").replace("+psycopg", "")) 
        with conn.cursor() as cur:
            cur.execute("SELECT DISTINCT session_id FROM chat_history ORDER BY session_id DESC")
            rows = cur.fetchall()
            return [{"id": r[0], "title": f"Chat {r[0][:8]}"} for r in rows]
    except Exception as e:
        print(f"Session Fetch Error: {e}")
        return []

@app.get("/sessions/{session_id}/messages")
def get_messages(session_id: str):
    """Fetch messages and format for Frontend"""
    try:
        history = get_chat_history(session_id)
        messages = history.messages # LangChain fetches objects
        
        formatted_msgs = []
        for msg in messages:
            # Convert 'HumanMessage' -> 'user', 'AIMessage' -> 'ai'
            role = "user" if msg.type == "human" else "ai"
            formatted_msgs.append({"role": role, "content": msg.content})
            
        return formatted_msgs
    except Exception as e:
        print(f"Fetch Error: {e}")
        return []

@app.delete("/sessions/{session_id}")
def delete_session(session_id: str):
    try:
        history = get_chat_history(session_id)
        history.clear() # LangChain's built-in clear
        return {"status": "success"}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)