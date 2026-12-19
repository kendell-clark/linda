"""Accessibility support for Konversation IRC conversations on Linux."""

import appModuleHandler
import chatSupport

from linuxPlatform.atspi import handler as atspiHandler
from linuxPlatform.atspi.client import AppHung, NodeGone


class AppModule(appModuleHandler.AppModule):
	#: Receive messages from both selected and background conversations.
	backgroundEvents = frozenset({"atspiTextInserted"})

	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		self._chatOwner = object()

	def terminate(self):
		chatSupport.history.removeOwner(self._chatOwner)
		super().terminate()

	def event_atspiTextInserted(self, obj, nextHandler, text, offset, length):
		# QTextBrowser appends a paragraph, then reports its formatting
		# changes as a deletion and another insertion. Only process the
		# original paragraph insertion to avoid duplicate messages.
		if not text.startswith("\u2029"):
			nextHandler()
			return

		node = getattr(obj, "node", None)
		if node is None:
			nextHandler()
			return

		try:
			client = atspiHandler.client()
			states = client.states(node)
			if (
				client.role(node) != "label"
				or not {"focusable", "multi-line", "read-only"} <= states
				or "editable" in states
				or not {"Text", "EditableText"} <= client.interfaces(node)
			):
				nextHandler()
				return

			parent = client.parent(node)
			if parent is None or client.role(parent) != "filler":
				nextHandler()
				return

			showing = "showing" in states
		except (AppHung, NodeGone):
			return

		message = chatSupport.history.add(text, owner=self._chatOwner)
		if message is not None and showing:
			chatSupport.history.present(message)
