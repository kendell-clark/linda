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

	def test_review(self):
		self.history.add("Test message")
		with patch("chatSupport.ui.message") as speak:
			self.history.review(1)
			speak.assert_called_once_with("Test message")

	def test_clear(self):
		self.history.add("Test message")
		self.history.clear()
		self.assertIsNone(self.history.get(1))
