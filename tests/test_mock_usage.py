from unittest.mock import Mock

from src.app import add


def test_add_calls_dependency():
    # Updated to use unittest.mock from the standard library instead of external mock package.
    spy = Mock(side_effect=add)
    result = spy(1, 2)
    assert result == 3
    spy.assert_called_once_with(1, 2)
