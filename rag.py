import sqlite3
import chromadb


class EmailRAG:
    """
    Indexes SQLite emails into ChromaDB for semantic (meaning-based) search.
    """

    def __init__(self, db_path: str = "emails.db", persist_dir: str = "chroma_db"):
        self.db_path = db_path
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.collection = self.client.get_or_create_collection(name="emails")

    def index_emails(self):
        """
        Load all emails from SQLite and upsert them into ChromaDB.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                emails.id,
                contacts.name AS sender,
                contacts.email AS sender_email,
                emails.subject,
                emails.body,
                emails.timestamp
            FROM emails
            JOIN contacts ON emails.sender_id = contacts.id
        """)
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return 0

        ids = [f"email_{row[0]}" for row in rows]
        documents = [
            f"From: {row[1]} ({row[2]}) | Date: {row[5]} | Subject: {row[3]} | Body: {row[4]}"
            for row in rows
        ]
        metadatas = [
            {
                "email_id": row[0],
                "sender": row[1],
                "sender_email": row[2],
                "subject": row[3],
                "timestamp": row[5],
            }
            for row in rows
        ]

        self.collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
        )
        return len(rows)

    def search(self, query: str, n_results: int = 5) -> list[dict]:
        """
        Retrieve semantically relevant emails for a natural-language query.
        """
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results,
        )

        matches = []
        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        for doc, meta, dist in zip(docs, metas, distances):
            matches.append({
                "email_id": meta.get("email_id"),
                "sender": meta.get("sender"),
                "subject": meta.get("subject"),
                "timestamp": meta.get("timestamp"),
                "distance": round(dist, 4),
                "content": doc,
            })
        return matches


# Shared RAG instance and agent-callable tool
_email_rag = EmailRAG()
_email_rag.index_emails()


def semantic_search_emails(query: str, n_results: int = 5) -> list[dict]:
    """
    Search emails by meaning and topic using vector similarity (RAG).
    Use this when keyword search is too narrow or when searching by concept/intent.
    """
    return _email_rag.search(query=query, n_results=n_results)


if __name__ == "__main__":
    count = _email_rag.index_emails()
    print(f"Indexed {count} emails into ChromaDB.\n")

    test_query = "turning in my final work before next week"
    print(f"Semantic query: '{test_query}'")
    for item in semantic_search_emails(test_query, n_results=3):
        print(f"  - [ID {item['email_id']}] {item['subject']} (dist: {item['distance']})")