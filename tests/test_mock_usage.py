from unittest.mock import Mock

from src.app import add


def test_add_calls_dependency():
    # This simulates the pre-PR behaviour where an external 'mock' package is required.
    spy = Mock(side_effect=add)
    result = spy(1, 2)
    assert result == 3
    spy.assert_called_once_with(1, 2)
