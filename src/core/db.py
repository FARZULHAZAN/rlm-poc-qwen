import sqlite3
import os

SESSIONS_DIR = "sessions"
os.makedirs(SESSIONS_DIR, exist_ok=True)

def get_db_path(session_id):
    """Returns the file path for a specific session ID."""
    return os.path.join(SESSIONS_DIR, f"session_{session_id}.db")

def init_session_db(session_id):
    """Initializes a fresh DB for the new session."""
    db_path = get_db_path(session_id)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 1. FTS Table for Documents (Same as before)
    cursor.execute('''
        CREATE VIRTUAL TABLE IF NOT EXISTS documents_fts 
        USING fts5(filename, content, page_num);
    ''')

    # 2. NEW: Chat History Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT,
            content TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        );
    ''')
    
    conn.commit()
    conn.close()
    return db_path

def save_chat_message(session_id, role, content):
    """Saves a message to the session's DB."""
    conn = sqlite3.connect(get_db_path(session_id))
    cursor = conn.cursor()
    cursor.execute("INSERT INTO chat_history (role, content) VALUES (?, ?)", (role, content))
    conn.commit()
    conn.close()

def load_chat_history(session_id):
    """Loads past chat history for this session."""
    if not os.path.exists(get_db_path(session_id)):
        return []
        
    conn = sqlite3.connect(get_db_path(session_id))
    cursor = conn.cursor()
    cursor.execute("SELECT role, content FROM chat_history ORDER BY id ASC")
    rows = cursor.fetchall()
    conn.close()
    return [{"role": r[0], "content": r[1]} for r in rows]

def process_and_index(session_id, filename, full_text):
    """Indexes documents into the SPECIFIC session DB."""
    db_path = get_db_path(session_id)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Clear previous entries for this specific file in this session
    cursor.execute("DELETE FROM documents_fts WHERE filename = ?", (filename,))

    chunks = full_text.split("\n\n")
    count = 0
    for i, chunk in enumerate(chunks):
        clean_chunk = chunk.strip()
        if len(clean_chunk) > 50:
            cursor.execute(
                "INSERT INTO documents_fts (filename, content, page_num) VALUES (?, ?, ?)", 
                (filename, clean_chunk, i+1)
            )
            count += 1
            
    conn.commit()
    conn.close()
    return count