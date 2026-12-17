import pytest
from models import Direction, Elevator, Elevator_Status, Elevator_type, Passenger, Passenger_Status
from output import print_results, print_state


@pytest.mark.parametrize(
    "direction, expected_text",
    [
        (Direction.UP, "вверх"),
        (Direction.DOWN, "вниз"),
        (Direction.STAND, "стоит"),
    ],
)
def test_print_state_shows_elevator(capsys, direction, expected_text):
    elevator = Elevator(1, 1, Elevator_type.BASIC, 2, 3, "fifo")
    elevator.direction = direction

    result = print_state(10, [elevator])
    output = capsys.readouterr().out

    assert result is None
    assert "Время: 10 с" in output
    assert "Лифт 1: этаж 3" in output
    assert "На месте" in output
    assert f"направление: {expected_text}" in output
    assert "загрузка: 0/2" in output
    assert "назначено заявок: 0" in output


@pytest.mark.parametrize("status", [Elevator_Status.STOP, Elevator_Status.MOVE])
def test_print_state_shows_status(capsys, status):
    elevator = Elevator(1, 1, Elevator_type.BASIC, 2, 3, "fifo")
    elevator.status = status

    print_state(10, [elevator])
    output = capsys.readouterr().out

    assert status.value in output


def test_print_state_handles_empty_list(capsys):
    result = print_state(0, [])
    output = capsys.readouterr().out

    assert result is None
    assert output == "\nВремя: 0 с\n"
    assert "Лифт" not in output


def test_print_state_shows_load_without_changing_data(capsys):
    elevator = Elevator(1, 1, Elevator_type.BASIC, 2, 1, "fifo")
    passenger = Passenger("Анна", 1, 4, 0)
    passenger.status = Passenger_Status.GOING
    passenger.assigned_elevator_id = 1
    request = Passenger("Борис", 2, 5, 0)
    request.status = Passenger_Status.WAITING
    request.assigned_elevator_id = 1
    elevator.passengers.append(passenger)
    elevator.assigned_requests.append(request)

    print_state(2, [elevator])
    output = capsys.readouterr().out

    assert "загрузка: 1/2" in output
    assert "назначено заявок: 1" in output
    assert elevator.position == 1
    assert elevator.passengers == [passenger]
    assert elevator.assigned_requests == [request]
    assert passenger.status == Passenger_Status.GOING
    assert request.status == Passenger_Status.WAITING


def test_print_results_counts_arrived_passenger(capsys):
    passenger = Passenger("Анна", 1, 5, 0)
    passenger.status = Passenger_Status.ARRIVED

    result = print_results([passenger], 10)
    output = capsys.readouterr().out

    assert result is None
    assert "Итоги моделирования" in output
    assert "Анна: 1 -> 5, Приехал" in output
    assert "Доставлено пассажиров: 1/1" in output
    assert "Общее время обслуживания: 10 с" in output
    assert passenger.status == Passenger_Status.ARRIVED


@pytest.mark.parametrize(
    "status",
    [
        Passenger_Status.PENDING,
        Passenger_Status.WAITING,
        Passenger_Status.GOING,
    ],
)
def test_print_results_does_not_count_unfinished_trip(capsys, status):
    passenger = Passenger("Анна", 1, 5, 0)
    passenger.status = status

    print_results([passenger], 10)
    output = capsys.readouterr().out

    assert f"Анна: 1 -> 5, {status.value}" in output
    assert "Доставлено пассажиров: 0/1" in output
    assert "Доставлено пассажиров: 1/1" not in output
    assert passenger.status == status


def test_print_results_counts_only_arrived_passengers(capsys):
    first = Passenger("Анна", 1, 5, 0)
    first.status = Passenger_Status.ARRIVED
    second = Passenger("Борис", 4, 2, 1)
    second.status = Passenger_Status.WAITING

    print_results([first, second], 12)
    output = capsys.readouterr().out

    assert "Анна: 1 -> 5, Приехал" in output
    assert f"Борис: 4 -> 2, {second.status.value}" in output
    assert "Доставлено пассажиров: 1/2" in output
    assert "Общее время обслуживания: 12 с" in output


def test_print_results_handles_empty_list(capsys):
    result = print_results([], 0)
    output = capsys.readouterr().out

    assert result is None
    assert "Итоги моделирования" in output
    assert "Доставлено пассажиров: 0/0" in output
    assert "Общее время обслуживания: 0 с" in output
