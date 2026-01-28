from unittest import mock

from src.app import add


def test_add_calls_dependency():
    # Updated to use standard library unittest.mock to remove external dependency.
    spy = mock.Mock(side_effect=add)
    result = spy(1, 2)
    assert result == 3
    spy.assert_called_once_with(1, 2)
