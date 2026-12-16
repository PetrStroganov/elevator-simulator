import pytest

import client
from models import Elevator_type, Passenger_Status


@pytest.mark.parametrize(
    "values",
    [
        ["3"],
        ["abc", "0", "6", "3"],
    ],
)
def test_read_number(values):
    answers = iter(values)
    client.input = lambda prompt: next(answers)

    try:
        result = client.read_number("Число: ", minimum=1, maximum=5)

        assert result == 3
        assert type(result) is int
    finally:
        del client.input


@pytest.mark.parametrize(
    "speed_answers",
    [
        ["1.5"],
        ["nan", "inf", "-1", "0", "1.5"],
    ],
)
def test_read_elevators(speed_answers):
    values = ["1"] + speed_answers + ["2", "1", "3", "2"]
    answers = iter(values)
    client.input = lambda prompt: next(answers)

    try:
        elevators = client.read_elevators(5)

        assert len(elevators) == 1
        assert elevators[0].id == 1
        assert elevators[0].speed == 1.5
        assert elevators[0].capacity == 2
        assert elevators[0].type == Elevator_type.BASIC
        assert elevators[0].position == 3
        assert elevators[0].algorithm == "direction"
    finally:
        del client.input


@pytest.mark.parametrize(
    "values",
    [
        ["1", "Анна", "1", "4", "0.5"],
        ["1", "", "Анна", "1", "1", "4", "-1", "0.5"],
    ],
)
def test_read_passengers(values):
    answers = iter(values)
    client.input = lambda prompt: next(answers)

    try:
        passengers = client.read_passengers(5)

        assert len(passengers) == 1
        assert passengers[0].name == "Анна"
        assert passengers[0].start_floor == 1
        assert passengers[0].end_floor == 4
        assert passengers[0].appear_time == 0.5
        assert passengers[0].status == Passenger_Status.PENDING
    finally:
        del client.input


@pytest.mark.parametrize(
    "interval_answers",
    [
        ["60"],
        ["0", "60"],
    ],
)
def test_read_settings(interval_answers):
    values = [
        "5",                         # Этажи.
        "1", "1", "2", "1", "3", "1",  # Один лифт.
        "1", "Анна", "1", "4", "0",    # Один пассажир.
    ] + interval_answers
    answers = iter(values)
    client.input = lambda prompt: next(answers)

    try:
        settings = client.read_settings()

        assert isinstance(settings, tuple)
        elevators, passengers, interval = settings
        assert len(elevators) == 1
        assert elevators[0].algorithm == "fifo"
        assert len(passengers) == 1
        assert passengers[0].name == "Анна"
        assert interval == 60
    finally:
        del client.input
