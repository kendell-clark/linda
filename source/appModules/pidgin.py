"""Accessibility support for Pidgin chat conversations on Linux."""

import appModuleHandler
import chatSupport

from linuxPlatform.atspi import handler as atspiHandler
from linuxPlatform.atspi.client import AppHung, NodeGone


class AppModule(appModuleHandler.AppModule):
	#: Receive inserted conversation text even while another app has focus.
	backgroundEvents = frozenset({"atspiTextInserted"})

	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		self._chatOwner = object()

	def terminate(self):
		chatSupport.history.removeOwner(self._chatOwner)
		super().terminate()

	def event_atspiTextInserted(
		self, obj, nextHandler, text, offset, length
	):
		node = getattr(obj, "node", None)
		if node is None:
			nextHandler()
			return

		try:
			client = atspiHandler.client()
			states = client.states(node)
			if (
				client.role(node) != "text"
				or "editable" in states
				or "multi-line" not in states
			):
				nextHandler()
				return

			parent = client.parent(node)
			if parent is None or client.role(parent) != "scroll pane":
				nextHandler()
				return

			showing = "showing" in states
		except (AppHung, NodeGone):
			return

		message = chatSupport.history.add(text, owner=self._chatOwner)
		if message is not None and showing:
			chatSupport.history.present(message)
