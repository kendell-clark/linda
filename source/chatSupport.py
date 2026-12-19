"""Shared message history and presentation for chat application modules."""

from collections import deque
from dataclasses import dataclass
import re

import config
import ui


_TIMESTAMP = re.compile(
	r"^(?:\(\d{1,2}:\d{2}(?::\d{2})?(?:\s*[AP]M)?\)|\[\d{1,2}:\d{2}(?::\d{2})?(?:\s*[AP]M)?\])\s*",
	re.IGNORECASE,
)


@dataclass(frozen=True)
class ChatMessage:
	text: str
	conversation: str = ""
	owner: object | None = None

	@property
	def announcement(self) -> str:
		return _TIMESTAMP.sub("", self.text).strip()


class ChatHistory:
	"""Bounded, in-memory history shared by supported chat applications."""

	def __init__(self, capacity: int = 9):
		self._messages: deque[ChatMessage] = deque(maxlen=capacity)

	def add(
		self, text: str, conversation: str = "", owner: object | None = None
	) -> ChatMessage | None:
		text = text.strip()
		if not text:
			return None
		message = ChatMessage(text, conversation, owner)
		self._messages.appendleft(message)
		return message

	def get(self, number: int) -> ChatMessage | None:
		if 1 <= number <= len(self._messages):
			return self._messages[number - 1]
		return None

	def clear(self) -> None:
		self._messages.clear()

	def removeOwner(self, owner: object) -> None:
		self._messages = deque(
			(message for message in self._messages if message.owner is not owner),
			maxlen=self._messages.maxlen,
		)

	def present(self, message: ChatMessage) -> None:
		if config.conf["presentation"]["reportDynamicContentChanges"]:
			ui.message(message.announcement)

	def review(self, number: int) -> None:
		message = self.get(number)
		if message is None:
			ui.message(_("No message available"))
			return
		ui.message(message.text)


# Shared, session-only history for supported chat applications.
history = ChatHistory()
