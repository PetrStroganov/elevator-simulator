import pytest
from unittest.mock import patch
from client import read_elevators, read_number, read_passengers, read_settings
from models import Elevator_type, Passenger_Status


def test_read_number_accepts_integer():
    with patch("builtins.input", side_effect=["3"]):
        result = read_number("Число: ", minimum=1, maximum=5)

    assert result == 3
    assert type(result) is int


def test_read_number_accepts_float():
    with patch("builtins.input", side_effect=["1.5"]):
        result = read_number("Число: ", number_type=float)

    assert result == 1.5
    assert type(result) is float


@pytest.mark.parametrize(
    "invalid_value, expected_message",
    [
        ("abc", "Введите число в правильном формате."),
        ("", "Введите число в правильном формате."),
        ("1.5", "Введите число в правильном формате."),
        ("0", "Значение должно быть не меньше 1."),
        ("6", "Значение должно быть не больше 5."),
    ],
)
def test_read_number_rejects_invalid_integer(
    capsys, invalid_value, expected_message
):
    with patch("builtins.input", side_effect=[invalid_value, "3"]):
        result = read_number("Число: ", minimum=1, maximum=5)

    output = capsys.readouterr().out

    assert result == 3
    assert expected_message in output


@pytest.mark.parametrize("invalid_value", ["nan", "inf", "-inf"])
def test_read_number_rejects_nonfinite_values(capsys, invalid_value):
    with patch("builtins.input", side_effect=[invalid_value, "2.5"]):
        result = read_number("Число: ", number_type=float)

    output = capsys.readouterr().out

    assert result == 2.5
    assert "Число должно быть конечным." in output


@pytest.mark.parametrize(
    "type_choice, algorithm_choice, expected_type, expected_algorithm",
    [
        ("1", "1", Elevator_type.BASIC, "fifo"),
        ("2", "2", Elevator_type.STRONG, "direction"),
    ],
)
def test_read_elevators_accepts_valid_data(
    type_choice, algorithm_choice, expected_type, expected_algorithm
):
    with patch(
        "builtins.input",
        side_effect=["1", "1.5", "2", type_choice, "3", algorithm_choice],
    ):
        elevators = read_elevators(5)

    assert len(elevators) == 1
    assert elevators[0].id == 1
    assert elevators[0].speed == 1.5
    assert elevators[0].capacity == 2
    assert elevators[0].type == expected_type
    assert elevators[0].position == 3
    assert elevators[0].algorithm == expected_algorithm
    assert elevators[0].passengers == []
    assert elevators[0].assigned_requests == []


def test_read_elevators_rejects_invalid_parameters(capsys):
    with patch(
        "builtins.input",
        side_effect=[
            "0", "1",
            "-1", "0", "1.5",
            "0", "2",
            "3", "1",
            "0", "6", "3",
            "0", "2",
        ],
    ):
        elevators = read_elevators(5)

    output = capsys.readouterr().out

    assert len(elevators) == 1
    assert elevators[0].speed == 1.5
    assert elevators[0].capacity == 2
    assert elevators[0].type == Elevator_type.BASIC
    assert elevators[0].position == 3
    assert elevators[0].algorithm == "direction"
    assert "Значение должно быть не меньше 1." in output
    assert "Значение должно быть не меньше 0." in output
    assert "Скорость должна быть больше нуля." in output
    assert "Значение должно быть не больше 2." in output
    assert "Значение должно быть не больше 5." in output


def test_read_passengers_accepts_valid_data():
    with patch(
        "builtins.input",
        side_effect=["1", " Анна ", "1", "5", "0.5"],
    ):
        passengers = read_passengers(5)

    assert len(passengers) == 1
    assert passengers[0].name == "Анна"
    assert passengers[0].start_floor == 1
    assert passengers[0].end_floor == 5
    assert passengers[0].appear_time == 0.5
    assert passengers[0].status == Passenger_Status.PENDING
    assert passengers[0].assigned_elevator_id is None


@pytest.mark.parametrize(
    "answers, expected_message",
    [
        (
            ["1", "", "Анна", "1", "3", "0"],
            "Идентификатор не должен быть пустым.",
        ),
        (
            ["1", "   ", "Анна", "1", "3", "0"],
            "Идентификатор не должен быть пустым.",
        ),
        (
            ["1", "Анна", "0", "1", "3", "0"],
            "Значение должно быть не меньше 1.",
        ),
        (
            ["1", "Анна", "6", "1", "3", "0"],
            "Значение должно быть не больше 5.",
        ),
        (
            ["1", "Анна", "1", "1", "3", "0"],
            "Этажи отправления и назначения должны различаться.",
        ),
        (
            ["1", "Анна", "1", "3", "-1", "0"],
            "Значение должно быть не меньше 0.",
        ),
        (
            ["1", "Анна", "1", "3", "nan", "0"],
            "Число должно быть конечным.",
        ),
    ],
)
def test_read_passengers_rejects_invalid_data(
    capsys, answers, expected_message
):
    with patch("builtins.input", side_effect=answers):
        passengers = read_passengers(5)

    output = capsys.readouterr().out

    assert len(passengers) == 1
    assert passengers[0].name == "Анна"
    assert passengers[0].start_floor == 1
    assert passengers[0].end_floor == 3
    assert passengers[0].appear_time == 0
    assert expected_message in output


def test_read_passengers_rejects_duplicate_name(capsys):
    with patch(
        "builtins.input",
        side_effect=[
            "2",
            "Анна", "1", "3", "0",
            "Анна", "Борис", "2", "4", "1",
        ],
    ):
        passengers = read_passengers(5)

    output = capsys.readouterr().out

    assert len(passengers) == 2
    assert passengers[0].name == "Анна"
    assert passengers[1].name == "Борис"
    assert "Такой идентификатор уже используется." in output


def test_read_passengers_rejects_negative_count(capsys):
    with patch("builtins.input", side_effect=["-1", "0"]):
        passengers = read_passengers(5)

    output = capsys.readouterr().out

    assert passengers == []
    assert "Значение должно быть не меньше 0." in output


def test_read_settings_accepts_valid_data():
    with patch(
        "builtins.input",
        side_effect=[
            "5",
            "1", "1.5", "2", "1", "3", "2",
            "1", "Анна", "1", "4", "0.5",
            "60",
        ],
    ):
        elevators, passengers, interval = read_settings()

    assert len(elevators) == 1
    assert elevators[0].algorithm == "direction"
    assert len(passengers) == 1
    assert passengers[0].name == "Анна"
    assert passengers[0].end_floor == 4
    assert interval == 60


def test_read_settings_rejects_invalid_floors_and_interval(capsys):
    with patch(
        "builtins.input",
        side_effect=[
            "0", "5",
            "1", "1.5", "2", "1", "3", "2",
            "0",
            "0", "60",
        ],
    ):
        elevators, passengers, interval = read_settings()

    output = capsys.readouterr().out

    assert len(elevators) == 1
    assert passengers == []
    assert interval == 60
    assert output.count("Значение должно быть не меньше 1.") == 2
