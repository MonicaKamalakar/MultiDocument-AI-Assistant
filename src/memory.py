from collections import deque


class ConversationMemory:

    def __init__(self, max_messages=10):
        self.messages = deque(maxlen=max_messages)

    def add(self, role, content):
        self.messages.append({
            "role": role,
            "content": content
        })

    def clear(self):
        self.messages.clear()

    def get_context(self):
        if not self.messages:
            return ""

        history = []

        for message in self.messages:
            history.append(
                f"{message['role'].capitalize()}: {message['content']}"
            )

        return "\n".join(history)