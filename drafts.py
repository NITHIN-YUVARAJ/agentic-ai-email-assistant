import sqlite3
from datetime import datetime


connection = sqlite3.connect("emails.db")
cursor = connection.cursor()


# ==========================================
# CREATE A DRAFT
# ==========================================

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
    "john@gmail.com",
    "Re: Python Project",
    "Hi John, yes, let's discuss the Python project tomorrow.",
    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "draft"
))


draft_id = cursor.lastrowid

connection.commit()

print(f"Draft created successfully! Draft ID: {draft_id}")


# ==========================================
# READ THE DRAFT
# ==========================================

cursor.execute("""
SELECT *
FROM drafts
WHERE id = ?
""", (draft_id,))

draft = cursor.fetchone()

print("\nCreated Draft:")
print(draft)


# ==========================================
# UPDATE THE DRAFT
# ==========================================

cursor.execute("""
UPDATE drafts
SET body = ?
WHERE id = ?
""", (
    "Hi John, yes, let's discuss the Python project tomorrow at 10 AM.",
    draft_id
))

connection.commit()

print("\nDraft updated successfully!")


# ==========================================
# READ UPDATED DRAFT
# ==========================================

cursor.execute("""
SELECT *
FROM drafts
WHERE id = ?
""", (draft_id,))

updated_draft = cursor.fetchone()

print("\nUpdated Draft:")
print(updated_draft)

# ==========================================
# DELETE THE TEST DRAFT
# ==========================================

cursor.execute("""
DELETE FROM drafts
WHERE id = ?
""", (draft_id,))

connection.commit()

print("\nTest draft deleted successfully!")
connection.close()