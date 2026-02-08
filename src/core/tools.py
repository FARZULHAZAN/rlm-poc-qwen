import sqlite3

class DatabaseTools:
    def __init__(self, db_path):  # <--- Now accepts db_path
        self.db_path = db_path

    def search(self, query):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            sql = """
                SELECT rowid, snippet(documents_fts, 1, '**', '**', '...', 20) 
                FROM documents_fts 
                WHERE documents_fts MATCH ? 
                ORDER BY rank LIMIT 5
            """
            cursor.execute(sql, (query,))
            results = cursor.fetchall()
            if not results: return "No results."
            
            return "\n".join([f"[ID: {r[0]}] {r[1]}" for r in results])
        except Exception as e:
            return f"Error: {e}"
        finally:
            conn.close()

    def read_chunk(self, chunk_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT content FROM documents_fts WHERE rowid = ?", (chunk_id,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else "Chunk not found."