import unittest
from unittest.mock import MagicMock
from port_closed import refused


class ShutdownTest(unittest.TestCase):
    def test_refused(self):
        self.assertTrue(refused(MagicMock(side_effect=ConnectionRefusedError())))

    def test_connected(self):
        self.assertFalse(refused(MagicMock()))

    def test_other_errors(self):
        for failure in (TimeoutError, PermissionError, ConnectionResetError, OSError):
            with self.subTest(failure=failure), self.assertRaises(failure):
                refused(MagicMock(side_effect=failure()))


if __name__ == '__main__':
    unittest.main()
