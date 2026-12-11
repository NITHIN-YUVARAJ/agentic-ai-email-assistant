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
from gmail_tools import (
    gmail_search_emails,
    gmail_get_unread_emails,
    gmail_get_starred_emails,
    gmail_mark_as_read,
    gmail_star_email,
    gmail_create_draft,
)
from memory import ConversationMemory
from rag import semantic_search_emails

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

EMAIL_TOOLS = [
    # Local SQLite + RAG tools
    search_emails,
    semantic_search_emails,
    get_email,
    get_unread_emails,
    get_starred_emails,
    mark_email_as_read,
    star_email,
    create_draft,
    # Real Gmail API tools
    gmail_search_emails,
    gmail_get_unread_emails,
    gmail_get_starred_emails,
    gmail_mark_as_read,
    gmail_star_email,
    gmail_create_draft,
]

TOOL_MAP = {func.__name__: func for func in EMAIL_TOOLS}

# Both local and real Gmail state-changing tools require explicit approval
SENSITIVE_TOOLS = {
    "mark_email_as_read",
    "star_email",
    "create_draft",
    "gmail_mark_as_read",
    "gmail_star_email",
    "gmail_create_draft",
}

SYSTEM_INSTRUCTION = """
You are Nithin's AI Email Assistant.
You have access to both local test database tools (search_emails, semantic_search_emails, get_email,
get_unread_emails, get_starred_emails, mark_email_as_read, star_email, create_draft) and real Gmail tools
(gmail_search_emails, gmail_get_unread_emails, gmail_get_starred_emails, gmail_mark_as_read,
gmail_star_email, gmail_create_draft).
When the user asks about their real Gmail account or real inbox, prefer the gmail_* tools.
For local demo/test queries or semantic topic search over sample emails, use the local/RAG tools.
Use conversation history to resolve follow-up references like "that email" or "him".
Be concise, clear, and helpful.
"""


def confirm_tool_execution(fn_name: str, fn_args: dict) -> bool:
    """
    Ask the user for permission before running a sensitive tool.
    """
    print("\n[Permission Required]")
    print(f"  Action : {fn_name}")
    print(f"  Details: {fn_args}")
    while True:
        choice = input("  Approve this action? (y/n): ").strip().lower()
        if choice in ("y", "yes"):
            return True
        if choice in ("n", "no"):
            return False
        print("  Please enter 'y' or 'n'.")


def run_agent(user_prompt: str, memory: ConversationMemory, max_steps: int = 5) -> str:
    """
    Manual Agent Loop with Memory, RAG Search, Gmail API Tools, and Permission Gate.
    """
    memory.add_user_message(user_prompt)

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        tools=EMAIL_TOOLS,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        temperature=0,
    )

    for step in range(1, max_steps + 1):
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=memory.get_history(),
            config=config,
        )

        candidate_content = response.candidates[0].content
        memory.add_content(candidate_content)

        function_calls = [
            part.function_call
            for part in candidate_content.parts
            if part.function_call
        ]

        if not function_calls:
            return response.text

        tool_response_parts = []
        for fn_call in function_calls:
            fn_name = fn_call.name
            fn_args = dict(fn_call.args) if fn_call.args else {}
            print(f"  [Step {step}] Requested tool: {fn_name}({fn_args})")

            if fn_name not in TOOL_MAP:
                result = f"Error: Unknown tool '{fn_name}'"
            elif fn_name in SENSITIVE_TOOLS and not confirm_tool_execution(fn_name, fn_args):
                print("  Action cancelled by user.")
                result = f"Action '{fn_name}' was not executed because the user declined permission."
            else:
                result = TOOL_MAP[fn_name](**fn_args)

            tool_response_parts.append(
                types.Part.from_function_response(
                    name=fn_name,
                    response={"result": result},
                )
            )

        memory.add_content(types.Content(role="user", parts=tool_response_parts))

    return "Stopped: Maximum reasoning steps reached."


if __name__ == "__main__":
    memory = ConversationMemory()
    print("AI Email Assistant ready! (Type 'exit' to quit, 'clear' to reset memory)\n")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() == "exit":
            break
        if user_input.lower() == "clear":
            memory.clear()
            print("Memory cleared.\n")
            continue

        reply = run_agent(user_input, memory)
        print(f"\nAssistant: {reply}\n")