"""Tests for shared chat message history."""

import unittest
from unittest.mock import patch

import chatSupport


class TestChatHistory(unittest.TestCase):
	def setUp(self):
		self.history = chatSupport.ChatHistory()

	def test_orderAndCapacity(self):
		for number in range(1, 12):
			self.history.add(str(number))
		self.assertEqual(self.history.get(1).text, "11")
		self.assertEqual(self.history.get(9).text, "3")
		self.assertIsNone(self.history.get(10))
		self.assertIsNone(self.history.get(0))

	def test_emptyMessage(self):
		self.assertIsNone(self.history.add(" \n "))
		self.assertIsNone(self.history.get(1))

	def test_ownerCleanup(self):
		first = object()
		second = object()
		self.history.add("First", owner=first)
		self.history.add("Second", owner=second)
		self.history.add("Third", owner=first)
		self.history.removeOwner(first)
		self.assertEqual(self.history.get(1).text, "Second")
		self.assertIsNone(self.history.get(2))

	def test_timestamp(self):
		message = self.history.add("(08:30:00 AM) Test message")
		self.assertEqual(message.announcement, "Test message")

	def test_bracketedTimestamp(self):
		for timestamp in ("[10:43]", "[10:43:25]", "[10:43 AM]"):
			with self.subTest(timestamp=timestamp):
				message = self.history.add(
					"\u2029" + timestamp + " <kendell> Test message"
				)
				self.assertEqual(
					message.announcement, "<kendell> Test message"
				)

	def test_nonTimestampBrackets(self):
		message = self.history.add("[notice] Test message")
		self.assertEqual(message.announcement, "[notice] Test message")

	def test_dynamicContentEnabled(self):
		message = self.history.add("[10:43] Test message")
		with (
			patch("chatSupport.config.conf", {
				"presentation": {"reportDynamicContentChanges": True}
			}),
			patch("chatSupport.ui.message") as speak,
		):
			self.history.present(message)
			speak.assert_called_once_with("Test message")

	def test_dynamicContentDisabled(self):
		message = self.history.add("[10:43] Test message")
		with (
			patch("chatSupport.config.conf", {
				"presentation": {"reportDynamicContentChanges": False}
			}),
			patch("chatSupport.ui.message") as speak,
		):
			self.history.present(message)
			speak.assert_not_called()
		self.assertEqual(self.history.get(1), message)

	def test_review(self):
		self.history.add("Test message")
		with patch("chatSupport.ui.message") as speak:
			self.history.review(1)
			speak.assert_called_once_with("Test message")

	def test_clear(self):
		self.history.add("Test message")
		self.history.clear()
		self.assertIsNone(self.history.get(1))
