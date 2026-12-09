"""Keep the original test script as an entry point."""

import unittest

if __name__ == "__main__":
    if __package__:
        from . import test_schedules
    else:
        import test_schedules
    unittest.main(module=test_schedules)
