from collections import deque
from unittest import TestCase
from unittest.mock import patch

from terminado.management import MaxTerminalsReached, NamedTermManager


class FakePty:
    def __init__(self, fd):
        self.fd = fd
        self.closed = False

    def close(self):
        self.closed = True


class FakeTerminal:
    def __init__(self, fd):
        self.ptyproc = FakePty(fd)
        self.clients = []
        self.term_name = None
        self.read_buffer = deque(maxlen=10)


class TestNamedTermManager(TestCase):
    def make_manager(self, **kwargs):
        manager = NamedTermManager(shell_command=["bash"], **kwargs)
        next_fd = [100]

        def new_terminal(**kw):
            next_fd[0] += 1
            return FakeTerminal(next_fd[0])

        def start_reading(term):
            manager.ptys_by_fd[term.ptyproc.fd] = term

        manager.new_terminal = new_terminal
        manager.start_reading = start_reading
        return manager

    @patch("terminado.management.IOLoop")
    def test_new_named_terminal_enforces_max_terminals(self, ioloop):
        manager = self.make_manager(max_terminals=1)
        manager.new_named_terminal()
        with self.assertRaises(MaxTerminalsReached):
            manager.new_named_terminal()

    @patch("terminado.management.IOLoop")
    def test_new_named_terminal_reuses_an_existing_name(self, ioloop):
        manager = self.make_manager()
        name, first = manager.new_named_terminal(name="1")
        same_name, second = manager.new_named_terminal(name="1")
        self.assertEqual(same_name, "1")
        self.assertEqual(name, "1")
        self.assertIs(second, first)
        self.assertEqual(len(manager.terminals), 1)

    @patch("terminado.management.IOLoop")
    def test_on_eof_keeps_a_different_terminal_with_the_same_name(self, ioloop):
        manager = self.make_manager()
        first = manager.new_terminal()
        second = manager.new_terminal()
        first.term_name = second.term_name = "1"
        manager.ptys_by_fd[first.ptyproc.fd] = first
        manager.terminals["1"] = second
        manager.on_eof(first)
        self.assertIs(manager.terminals.get("1"), second)
        self.assertTrue(first.ptyproc.closed)
