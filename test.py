import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions import (
    search_emails,
    get_email,
    get_unread_emails,
    get_starred_emails,
    mark_email_as_read,
    star_email,
    create_draft,
)

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

email_tools = [
    search_emails,
    get_email,
    get_unread_emails,
    get_starred_emails,
    mark_email_as_read,
    star_email,
    create_draft,
]

# Using chats.create (recommended for AFC)
chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config=types.GenerateContentConfig(
        tools=email_tools,
        temperature=0,
    ),
)

user_prompt = "Which emails are starred right now?"
response = chat.send_message(user_prompt)

print("User:", user_prompt)
print("\nGemini Response:")
print(response.text)

# Inspect which function(s) Gemini called under the hood
print("\n--- Tool Call Trace ---")
for message in chat.get_history():
    for part in message.parts:
        if part.function_call:
            print(f"Called: {part.function_call.name}({part.function_call.args})")