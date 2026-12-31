"""Tests for Event class."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING

import pytest

from spond_classes import Event, Group

if TYPE_CHECKING:
    from collections.abc import Sequence

    from spond_classes.typing import DictFromJSON


@pytest.fixture
def simple_events_data() -> list[DictFromJSON]:
    """Simplest possible list of events data in this implementation.

    Mocks dict returned by `Spond.get_events()`.
    """
    return [
        {
            "id": "E1",
            "heading": "Event One",
            "responses": {
                "acceptedIds": [],
                "declinedIds": [],
                "unansweredIds": [],
                "waitinglistIds": [],
                "unconfirmedIds": [],
            },
            "type": "EVENT",
            "createdTime": "2020-12-31T19:00:00Z",
            "endTimestamp": "2024-08-15T11:00:00Z",
            "startTimestamp": "2021-07-06T06:00:00Z",
        }
    ]


def test_from_data_simple(simple_events_data: list[DictFromJSON]) -> None:
    """Test that `Event`s are created from the simplest possible data."""
    # arrange
    # act
    my_events = Event.list_from_data(simple_events_data)
    # assert
    assert isinstance(my_events[0], Event)


@pytest.fixture
def simple_event_data(simple_events_data: Sequence[DictFromJSON]) -> DictFromJSON:
    """Simplest possible single event data in this implementation.

    Mocks dict returned by `Spond.get_event()` or `Spond.get_events()[n].`
    """
    return simple_events_data[0]


def test_from_dict_simple(simple_event_data: DictFromJSON) -> None:
    """Test that an Event is created from the simplest possible data."""
    # arrange
    # act
    my_event = Event.from_dict(simple_event_data)
    # assert
    assert my_event.uid == "E1"
    assert my_event.heading == "Event One"
    assert my_event.responses.accepted_uids == []
    assert my_event.responses.declined_uids == []
    assert my_event.responses.unanswered_uids == []
    assert my_event.responses.waiting_list_uids == []
    assert my_event.responses.unconfirmed_uids == []
    assert my_event.type == "EVENT"
    assert my_event.created_time == datetime(2020, 12, 31, 19, tzinfo=UTC)
    assert my_event.end_time == datetime(2024, 8, 15, 11, tzinfo=UTC)
    assert my_event.start_time == datetime(2021, 7, 6, 6, tzinfo=UTC)
    # - optional:
    assert my_event.cancelled is None
    assert my_event.hidden is None
    assert my_event.invite_time is None
    assert my_event.group_uid is None
    # - properties:
    assert str(my_event) == (
        "Event(uid='E1', heading='Event One', start_time: 2021-07-06 06:00:00+00:00, …)"
    )
    assert my_event.url == "https://spond.com/client/sponds/E1/"
    assert my_event.is_cancelled is False
    assert my_event.is_hidden is False


def test_event_group(simple_event_data: DictFromJSON) -> None:
    """Match an event to a full group using only the recipient group's ID."""
    group = Group.from_dict(
        {
            "id": "G1",
            "name": "Group One",
            "members": [],
            "roles": [],
            "subGroups": [],
            "fieldDefs": [],
        },
    )
    event = Event.from_dict(
        {**simple_event_data, "recipients": {"group": {"id": "G1"}}},
    )

    assert event.group_uid == group.uid
    assert event.belongs_to(group)
    assert not event.belongs_to(group.model_copy(update={"uid": "G2"}))
    assert not Event.from_dict(simple_event_data).belongs_to(group)


def test_from_dict__not_dict_raises_type_error() -> None:
    """Test that TypeError is raised if arg is not a `dict`."""
    # arrange
    list_not_dict = ["Event One", "Event Two"]
    # assert
    with pytest.raises(TypeError):
        # Ignore Mypy error - test purposely passes incompatible type
        Event.from_dict(list_not_dict)  # type: ignore[arg-type]


@pytest.fixture
def complex_events_data() -> list[DictFromJSON]:
    """Event data with all implemented fields populated.

    Mocks dict returned by `Spond.get_event()` or `Spond.get_events()[n].`
    """
    return [
        {
            "id": "E2",
            "heading": "Event Two",
            "responses": {
                "acceptedIds": ["AC1"],
                "declinedIds": ["DC1"],
                "unansweredIds": ["UA1"],
                "waitinglistIds": ["WL1"],
                "unconfirmedIds": ["UC1"],
            },
            "type": "RECURRING",
            "createdTime": "2019-04-24T19:00:00Z",
            "endTimestamp": "2024-08-15T11:00:00Z",
            "startTimestamp": "2022-11-04T06:00:00Z",
            # optional:
            "cancelled": "True",
            "hidden": "True",
            "inviteTime": "2021-01-04T06:00:00Z",
        }
    ]


@pytest.fixture
def complex_event_data(complex_events_data: Sequence[DictFromJSON]) -> DictFromJSON:
    """Complex `Event`."""
    return complex_events_data[0]


def test_from_dict_additional_fields(complex_event_data: DictFromJSON) -> None:
    """Test that Event can be created with additional supported data."""
    # arrange
    # act
    my_event = Event.from_dict(complex_event_data)
    # assert
    # - optionally populated:
    assert my_event.responses.accepted_uids == ["AC1"]
    assert my_event.responses.declined_uids == ["DC1"]
    assert my_event.responses.unanswered_uids == ["UA1"]
    assert my_event.responses.waiting_list_uids == ["WL1"]
    assert my_event.responses.unconfirmed_uids == ["UC1"]
    # - optional:
    assert my_event.cancelled is True
    assert my_event.hidden is True
    assert my_event.invite_time == datetime(2021, 1, 4, 6, tzinfo=UTC)
    # - properties:
    assert my_event.is_cancelled is True
    assert my_event.is_hidden is True
