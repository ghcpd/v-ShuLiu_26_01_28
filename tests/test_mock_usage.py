from unittest import mock

from src.app import add


def test_add_calls_dependency():
    # Use standard library unittest.mock; external 'mock' is not required on Python 3.
    spy = mock.Mock(side_effect=add)
    result = spy(1, 2)
    assert result == 3
    spy.assert_called_once_with(1, 2)
