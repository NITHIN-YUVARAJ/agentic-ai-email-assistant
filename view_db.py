import sqlite3


connection = sqlite3.connect("emails.db")
cursor = connection.cursor()


# ==========================================
# USERS
# ==========================================

print("\nUSERS")
print("-" * 50)

cursor.execute("""
SELECT *
FROM users
""")

for row in cursor.fetchall():
    print(row)


# ==========================================
# CONTACTS
# ==========================================

print("\nCONTACTS")
print("-" * 50)

cursor.execute("""
SELECT *
FROM contacts
""")

for row in cursor.fetchall():
    print(row)


# ==========================================
# EMAILS
# ==========================================

print("\nEMAILS")
print("-" * 100)

cursor.execute("""
SELECT
    emails.id,
    contacts.name AS sender,
    users.name AS recipient,
    emails.subject,
    emails.timestamp,
    emails.is_read,
    emails.is_starred

FROM emails

JOIN contacts
    ON emails.sender_id = contacts.id

JOIN users
    ON emails.recipient_id = users.id

ORDER BY emails.id
""")


for row in cursor.fetchall():
    print(row)


# ==========================================
# DRAFTS
# ==========================================

print("\nDRAFTS")
print("-" * 50)

cursor.execute("""
SELECT *
FROM drafts
""")

for row in cursor.fetchall():
    print(row)


connection.close()