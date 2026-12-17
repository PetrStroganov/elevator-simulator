from algorithms import choose_direction_stop, choose_fifo_stop
from models import Elevator, ElevatorType, Passenger


def test_fifo_picks_first_request_even_if_another_is_closer():
    elevator = Elevator(1, 1, ElevatorType.BASIC, 2, 1, "fifo")
    first = Passenger("Иван", 4, 6, 0)
    second = Passenger("Олег", 2, 6, 1)
    elevator.assigned_requests.extend([first, second])

    assert choose_fifo_stop(elevator) == 4


def test_fifo_prioritizes_first_passenger_in_cabin():
    elevator = Elevator(1, 1, ElevatorType.BASIC, 3, 1, "fifo")
    elevator.passengers.extend([
        Passenger("Иван", 1, 6, 0),
        Passenger("Олег", 1, 4, 0),
    ])
    elevator.assigned_requests.append(Passenger("Анна", 2, 3, 1))

    assert choose_fifo_stop(elevator) == 6


def test_fifo_returns_none_without_requests():
    elevator = Elevator(1, 1, ElevatorType.BASIC, 2, 1, "fifo")

    assert choose_fifo_stop(elevator) is None


def test_direction_returns_none_without_requests():
    elevator = Elevator(1, 1, ElevatorType.BASIC, 2, 1, "direction")

    assert choose_direction_stop(elevator) is None


def test_direction_chooses_nearest_request_when_empty():
    elevator = Elevator(1, 1, ElevatorType.BASIC, 2, 5, "direction")
    elevator.assigned_requests = [
        Passenger("Иван", 1, 8, 0),
        Passenger("Анна", 6, 8, 1),
    ]

    assert choose_direction_stop(elevator) == 6


def test_direction_picks_up_passenger():
    elevator = Elevator(1, 1, ElevatorType.BASIC, 2, 3, "direction")
    elevator.passengers.append(Passenger("Иван", 1, 7, 0))
    elevator.assigned_requests.append(Passenger("Анна", 5, 8, 1))

    assert choose_direction_stop(elevator) == 5


def test_direction_ignores_opposite_passenger():
    elevator = Elevator(1, 1, ElevatorType.BASIC, 2, 3, "direction")
    elevator.passengers.append(Passenger("Иван", 1, 7, 0))
    elevator.assigned_requests.append(Passenger("Анна", 5, 1, 1))

    assert choose_direction_stop(elevator) == 7
