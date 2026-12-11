import sqlite3


def search_emails(query: str):
    """
    Search emails by sender name, subject, or email body.
    """

    connection = sqlite3.connect("emails.db")
    cursor = connection.cursor()

    search_pattern = f"%{query}%"

    cursor.execute("""
        SELECT
            emails.id,
            contacts.name AS sender,
            contacts.email AS sender_email,
            emails.subject,
            emails.body,
            emails.timestamp,
            emails.is_read,
            emails.is_starred

        FROM emails

        JOIN contacts
            ON emails.sender_id = contacts.id

        WHERE
            contacts.name LIKE ?
            OR contacts.email LIKE ?
            OR emails.subject LIKE ?
            OR emails.body LIKE ?

        ORDER BY emails.timestamp DESC
    """, (
        search_pattern,
        search_pattern,
        search_pattern,
        search_pattern
    ))
    results = cursor.fetchall()
    connection.close()
    return results

def get_email(email_id: int):
    """
    Get one email using its ID.
    """

    connection = sqlite3.connect("emails.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            emails.id,
            contacts.name AS sender,
            contacts.email AS sender_email,
            emails.subject,
            emails.body,
            emails.timestamp,
            emails.is_read,
            emails.is_starred

        FROM emails

        JOIN contacts
            ON emails.sender_id = contacts.id

        WHERE emails.id = ?
    """, (email_id,))

    result = cursor.fetchone()

    connection.close()

    return result

def get_unread_emails():
    """
    Get all unread emails.
    """

    connection = sqlite3.connect("emails.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            emails.id,
            contacts.name AS sender,
            contacts.email AS sender_email,
            emails.subject,
            emails.body,
            emails.timestamp,
            emails.is_read,
            emails.is_starred

        FROM emails

        JOIN contacts
            ON emails.sender_id = contacts.id

        WHERE emails.is_read = 0

        ORDER BY emails.timestamp DESC
    """)

    results = cursor.fetchall()

    connection.close()

    return results
def get_starred_emails():
    """
    Get all starred emails.
    """

    connection = sqlite3.connect("emails.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            emails.id,
            contacts.name AS sender,
            contacts.email AS sender_email,
            emails.subject,
            emails.body,
            emails.timestamp,
            emails.is_read,
            emails.is_starred

        FROM emails

        JOIN contacts
            ON emails.sender_id = contacts.id

        WHERE emails.is_starred = 1

        ORDER BY emails.timestamp DESC
    """)

    results = cursor.fetchall()

    connection.close()
    return results 

def mark_email_as_read(email_id: int):
    """
    Mark an email as read using its ID.
    """

    connection = sqlite3.connect("emails.db")
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE emails
        SET is_read = 1
        WHERE id = ?
    """, (email_id,))

    connection.commit()

    updated = cursor.rowcount

    connection.close()

    return updated > 0    
def star_email(email_id: int, starred: bool=True):
    """
    Star or unstar an email using its ID.
    """

    connection = sqlite3.connect("emails.db")
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE emails
        SET is_starred = ?
        WHERE id = ?
    """, (int(starred), email_id))

    connection.commit()

    updated = cursor.rowcount

    connection.close()

    return updated > 0


from datetime import datetime


def create_draft(recipient_email: str, subject: str, body: str):
    """
    Create an email draft and save it in the database.
    """

    connection = sqlite3.connect("emails.db")
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO drafts (
            recipient_email,
            subject,
            body,
            created_at,
            status
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        recipient_email,
        subject,
        body,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "draft"
    ))

    draft_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return draft_id


    
    