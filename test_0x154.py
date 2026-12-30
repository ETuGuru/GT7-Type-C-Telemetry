"""Compatibility module. Run the full suite from the repository root."""

import unittest

from tests.test_0x154 import TimingTests


def load_tests(loader, tests, pattern):
    # Discovery already visits the canonical test module in tests/.
    return tests if pattern is None else unittest.TestSuite()


if __name__ == "__main__":
    unittest.main()
