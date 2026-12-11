import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import streamlit as st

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

st.set_page_config(
    page_title="AI Email Assistant",
    page_icon="✉️",
    layout="wide",
)

EMAIL_TOOLS = [
    search_emails,
    semantic_search_emails,
    get_email,
    get_unread_emails,
    get_starred_emails,
    mark_email_as_read,
    star_email,
    create_draft,
    gmail_search_emails,
    gmail_get_unread_emails,
    gmail_get_starred_emails,
    gmail_mark_as_read,
    gmail_star_email,
    gmail_create_draft,
]

TOOL_MAP = {func.__name__: func for func in EMAIL_TOOLS}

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


@st.cache_resource
def get_gemini_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env")
    return genai.Client(api_key=api_key)


def init_state():
    if "memory" not in st.session_state:
        st.session_state.memory = ConversationMemory()
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "pending_action" not in st.session_state:
        st.session_state.pending_action = None


def continue_agent_loop(max_steps: int = 5):
    """
    Advances the manual agent loop until either:
    - Gemini produces a final text reply, OR
    - A sensitive tool call needs user approval (pauses and sets st.session_state.pending_action).
    """
    client = get_gemini_client()
    memory: ConversationMemory = st.session_state.memory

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
            final_text = response.text or "Done."
            st.session_state.messages.append({"role": "assistant", "content": final_text})
            return

        # Check if the first requested tool requires permission
        first_call = function_calls[0]
        fn_name = first_call.name
        fn_args = dict(first_call.args) if first_call.args else {}

        if fn_name in SENSITIVE_TOOLS:
            remaining_calls = [
                {"name": c.name, "args": dict(c.args) if c.args else {}}
                for c in function_calls[1:]
            ]
            st.session_state.pending_action = {
                "step": step,
                "name": fn_name,
                "args": fn_args,
                "collected_responses": [],
                "remaining_calls": remaining_calls,
            }
            return

        # Safe (read-only) tool: execute immediately
        if fn_name in TOOL_MAP:
            result = TOOL_MAP[fn_name](**fn_args)
        else:
            result = f"Error: Unknown tool '{fn_name}'"

        st.session_state.messages.append({
            "role": "assistant",
            "content": f"*Called `{fn_name}`* with `{fn_args}`",
        })

        tool_part = types.Part.from_function_response(
            name=fn_name,
            response={"result": result},
        )
        memory.add_content(types.Content(role="user", parts=[tool_part]))

    st.session_state.messages.append({
        "role": "assistant",
        "content": "Stopped: Maximum reasoning steps reached.",
    })


def resolve_pending_action(approved: bool):
    """
    Runs after user clicks Approve or Reject on a sensitive tool prompt.
    """
    pending = st.session_state.pending_action
    if not pending:
        return

    memory: ConversationMemory = st.session_state.memory
    fn_name = pending["name"]
    fn_args = pending["args"]

    if approved:
        result = TOOL_MAP[fn_name](**fn_args)
        st.session_state.messages.append({
            "role": "assistant",
            "content": f"*Approved & executed `{fn_name}`* (`{fn_args}`) $\rightarrow$ `{result}`",
        })
    else:
        result = f"Action '{fn_name}' was not executed because the user declined permission."
        st.session_state.messages.append({
            "role": "assistant",
            "content": f"*Declined `{fn_name}`* (`{fn_args}`)",
        })

    responses = list(pending["collected_responses"])
    responses.append(
        types.Part.from_function_response(
            name=fn_name,
            response={"result": result},
        )
    )

    # If the model requested multiple tools in the same turn, check the next one
    remaining = list(pending["remaining_calls"])
    while remaining:
        nxt = remaining.pop(0)
        nxt_name = nxt["name"]
        nxt_args = nxt["args"]
        if nxt_name in SENSITIVE_TOOLS:
            st.session_state.pending_action = {
                "step": pending["step"],
                "name": nxt_name,
                "args": nxt_args,
                "collected_responses": responses,
                "remaining_calls": remaining,
            }
            return
        nxt_res = TOOL_MAP[nxt_name](**nxt_args) if nxt_name in TOOL_MAP else f"Error: Unknown tool '{nxt_name}'"
        responses.append(
            types.Part.from_function_response(
                name=nxt_name,
                response={"result": nxt_res},
            )
        )

    memory.add_content(types.Content(role="user", parts=responses))
    st.session_state.pending_action = None
    continue_agent_loop()


init_state()

# Sidebar controls
with st.sidebar:
    st.title("✉️ AI Email Assistant")
    st.caption("SQLite + ChromaDB RAG + Gemini + Gmail API")
    st.divider()
    st.markdown("**Active Capabilities**")
    st.markdown(
        "- SQLite Inbox & Drafts (`emails.db`)\n"
        "- Semantic Search (`chroma_db`)\n"
        "- Live Gmail (`gmail_auth` / `gmail_tools`)\n"
        "- Permission Gate for Write Actions"
    )
    st.divider()
    if st.button("Clear Conversation Memory", use_container_width=True):
        st.session_state.memory.clear()
        st.session_state.messages = []
        st.session_state.pending_action = None
        st.rerun()

st.header("Agentic Email Workspace")

# Render existing chat messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Render pending sensitive tool approval card if waiting
if st.session_state.pending_action:
    act = st.session_state.pending_action
    with st.chat_message("assistant"):
        st.warning(
            f"**Permission Required** — Action: `{act['name']}` | Arguments: `{act['args']}`"
        )
        col1, col2, _ = st.columns([1, 1, 4])
        with col1:
            if st.button("✅ Approve", key="approve_btn", use_container_width=True):
                resolve_pending_action(approved=True)
                st.rerun()
        with col2:
            if st.button("❌ Reject", key="reject_btn", use_container_width=True):
                resolve_pending_action(approved=False)
                st.rerun()

# Chat input box (disabled while waiting on an approval button)
prompt = st.chat_input(
    "Ask about your local or Gmail emails, create a draft, or update status...",
    disabled=st.session_state.pending_action is not None,
)

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.memory.add_user_message(prompt)
    continue_agent_loop()
    st.rerun()