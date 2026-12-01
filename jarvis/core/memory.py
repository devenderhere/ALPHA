from collections import deque


class ConversationMemory:
    def __init__(self, max_messages: int = 20) -> None:
        self.messages: deque[dict[str, str]] = deque(maxlen=max_messages)

    def add(self, role: str, content: str) -> None:
        self.messages.append({"role": role, "content": content})

    def clear(self) -> None:
        self.messages.clear()

    def context(self) -> list[dict[str, str]]:
        return list(self.messages)
