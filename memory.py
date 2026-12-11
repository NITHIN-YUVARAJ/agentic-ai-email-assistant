from google.genai import types


class ConversationMemory:
    """
    Stores multi-turn conversation history for the AI Email Assistant.
    Keeps a rolling window of recent turns so context stays relevant and fast.
    """

    def __init__(self, max_messages: int = 20):
        self.history: list[types.Content] = []
        self.max_messages = max_messages

    def add_user_message(self, text: str):
        self.history.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=text)],
            )
        )
        self._trim()

    def add_content(self, content: types.Content):
        self.history.append(content)
        self._trim()

    def get_history(self) -> list[types.Content]:
        return self.history

    def clear(self):
        self.history = []

    def _trim(self):
        # Keep the most recent messages while ensuring history starts on a user text turn
        if len(self.history) > self.max_messages:
            self.history = self.history[-self.max_messages:]
            while (
                self.history
                and (
                    self.history[0].role != "user"
                    or not self.history[0].parts[0].text
                )
            ):
                self.history.pop(0)