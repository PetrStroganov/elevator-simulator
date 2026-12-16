import pytest

from models import (
    Direction,
    Elevator,
    Elevator_type,
    Passenger,
    Passenger_Status,
)
from output import print_results, print_state


@pytest.mark.parametrize(
    "position, expected_floor",
    [
        (3, "3"),
        (2.5, "2.5"),
    ],
)
def test_print_state(capsys, position, expected_floor):
    elevator = Elevator(1, 1, Elevator_type.BASIC, 2, position, "fifo")

    print_state(10, [elevator])
    text = capsys.readouterr().out

    assert "Время: 10 с" in text
    assert f"Лифт 1: этаж {expected_floor}," in text
    assert elevator.status.value in text
    assert "направление: стоит" in text
    assert "загрузка: 0/2" in text
    assert "назначено заявок: 0" in text
    assert elevator.position == position
    assert elevator.direction == Direction.STAND


@pytest.mark.parametrize(
    "status, expected_count",
    [
        (Passenger_Status.ARRIVED, "1/1"),
        (Passenger_Status.WAITING, "0/1"),
    ],
)
def test_print_results(capsys, status, expected_count):
    passenger = Passenger("Анна", 1, 4, 0)
    passenger.status = status

    print_results([passenger], 12)
    text = capsys.readouterr().out

    assert "Итоги моделирования" in text
    assert f"Анна: 1 -> 4, {status.value}" in text
    assert f"Доставлено пассажиров: {expected_count}" in text
    assert "Общее время обслуживания: 12 с" in text
    assert passenger.status == status


def test_print_results_without_passengers(capsys):
    print_results([], 0)
    text = capsys.readouterr().out

    assert "Доставлено пассажиров: 0/0" in text
    assert "Общее время обслуживания: 0 с" in text
