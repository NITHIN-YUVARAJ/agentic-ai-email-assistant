import sqlite3


# Connect to database
connection = sqlite3.connect("emails.db")

# Create cursor
cursor = connection.cursor()


# ==========================================
# 1. ADD MAIN USER
# ==========================================

cursor.execute("""
INSERT OR IGNORE INTO users (name, email)
VALUES (?, ?)
""", ("Nithin", "nithin@gmail.com"))


# ==========================================
# 2. ADD CONTACTS
# ==========================================

contacts = [
    ("John", "john@gmail.com"),
    ("Ravi", "ravi@gmail.com"),
    ("Priya", "priya@gmail.com"),
    ("Arun", "arun@gmail.com")
]

cursor.executemany("""
INSERT OR IGNORE INTO contacts (name, email)
VALUES (?, ?)
""", contacts)


# ==========================================
# 3. GET NITHIN'S USER ID
# ==========================================

cursor.execute("""
SELECT id
FROM users
WHERE email = ?
""", ("nithin@gmail.com",))

user_id = cursor.fetchone()[0]


# ==========================================
# 4. GET CONTACT IDs
# ==========================================

cursor.execute("""
SELECT id, email
FROM contacts
""")

contact_rows = cursor.fetchall()


contact_ids = {}

for contact_id, email in contact_rows:
    contact_ids[email] = contact_id


# ==========================================
# 5. SAMPLE EMAILS
# ==========================================

emails = [

    (
        contact_ids["john@gmail.com"],
        user_id,
        "Python Project",
        "Hey Nithin, let's discuss the Python project tomorrow.",
        "2026-09-01 10:30",
        0,
        0
    ),

    (
        contact_ids["ravi@gmail.com"],
        user_id,
        "Meeting Tomorrow",
        "Don't forget about our meeting tomorrow at 10 AM.",
        "2026-09-01 08:15",
        1,
        0
    ),

    (
        contact_ids["priya@gmail.com"],
        user_id,
        "Agentic AI Research",
        "I found an interesting research paper about Agentic AI.",
        "2026-08-31 15:20",
        0,
        1
    ),

    (
        contact_ids["john@gmail.com"],
        user_id,
        "Database Discussion",
        "We should use SQLite for the first version of our project.",
        "2026-08-30 12:45",
        1,
        0
    ),

    (
        contact_ids["arun@gmail.com"],
        user_id,
        "Project Deadline",
        "The final project submission deadline is next Friday.",
        "2026-09-01 17:00",
        0,
        1
    ),

    (
        contact_ids["john@gmail.com"],
        user_id,
        "Python Functions",
        "I have some ideas for improving the Python functions in our project.",
        "2026-08-29 11:10",
        0,
        0
    ),

    (
        contact_ids["ravi@gmail.com"],
        user_id,
        "College Event",
        "The college technical event will be held this Saturday.",
        "2026-08-28 14:30",
        1,
        0
    ),

    (
        contact_ids["priya@gmail.com"],
        user_id,
        "AI Project Ideas",
        "Let's discuss some ideas for our next AI project.",
        "2026-08-27 09:45",
        0,
        0
    ),

    (
        contact_ids["arun@gmail.com"],
        user_id,
        "Project Presentation",
        "Please prepare the slides for the project presentation.",
        "2026-08-26 16:00",
        1,
        1
    ),

    (
        contact_ids["john@gmail.com"],
        user_id,
        "Python Learning Resources",
        "Here are some Python resources that may help with our project.",
        "2026-08-25 13:15",
        1,
        0
    ),

    (
        contact_ids["ravi@gmail.com"],
        user_id,
        "Team Meeting",
        "Can we schedule a team meeting for Wednesday?",
        "2026-08-24 10:20",
        0,
        0
    ),

    (
        contact_ids["priya@gmail.com"],
        user_id,
        "Machine Learning Research",
        "I found a useful article about machine learning models.",
        "2026-08-23 18:10",
        1,
        0
    ),

    (
        contact_ids["arun@gmail.com"],
        user_id,
        "Submission Reminder",
        "This is a reminder about the upcoming project submission.",
        "2026-08-22 09:00",
        0,
        1
    ),

    (
        contact_ids["john@gmail.com"],
        user_id,
        "Agent Architecture",
        "We should discuss the architecture of our AI agent.",
        "2026-08-21 14:40",
        0,
        0
    ),

    (
        contact_ids["priya@gmail.com"],
        user_id,
        "Internship Opportunity",
        "I came across an interesting AI internship opportunity.",
        "2026-08-20 11:30",
        1,
        1
    )
]


# ==========================================
# 6. INSERT EMAILS
# ==========================================

cursor.executemany("""
INSERT INTO emails (
    sender_id,
    recipient_id,
    subject,
    body,
    timestamp,
    is_read,
    is_starred
)
VALUES (?, ?, ?, ?, ?, ?, ?)
""", emails)


# Save changes
connection.commit()

# Close connection
connection.close()


print("User, contacts and 15 emails added successfully!")