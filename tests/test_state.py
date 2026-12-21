import pytest

from fastapi_components.state import State


def test_state_set_get_and_delete() -> None:
    state = State()
    state.foo = "bar"
    assert state.foo == "bar"

    del state.foo
    with pytest.raises(AttributeError, match="'State' object has no attribute 'foo'"):
        _ = state.foo


def test_state_initial_mapping() -> None:
    state = State({"answer": 42})
    assert state.answer == 42


def test_state_delete_missing_raises_attribute_error() -> None:
    state = State()
    with pytest.raises(AttributeError, match="'State' object has no attribute 'missing'"):
        del state.missing
