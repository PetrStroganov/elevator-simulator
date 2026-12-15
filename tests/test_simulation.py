import pytest

from models import Elevator, Elevator_type, Passenger, Passenger_Status
from simulation import (
    activate_requests,
    assign_requests,
    process_stop,
    run_simulation,
)


def test_passenger_appears_at_arrival_time():
    passenger = Passenger("Иван", 1, 5, 10)

    activate_requests([passenger], current_time=10)

    assert passenger.status == Passenger_Status.WAITING


def test_passenger_does_not_appear_early():
    passenger = Passenger("Иван", 1, 5, 15)

    activate_requests([passenger], current_time=10)

    assert passenger.status == Passenger_Status.PENDING


def test_going_passenger_keeps_status():
    passenger = Passenger("Иван", 1, 5, 10)
    passenger.status = Passenger_Status.GOING

    activate_requests([passenger], current_time=15)

    assert passenger.status == Passenger_Status.GOING


def test_passenger_waiting_after_arrival_time():
    passenger = Passenger("Иван", 1, 5, 10)

    activate_requests([passenger], current_time=15)

    assert passenger.status == Passenger_Status.WAITING


def test_boarding_removes_reservation():
    elevator = Elevator(
        id=1,
        speed=1,
        type=Elevator_type.BASIC,
        capacity=2,
        position=1,
        algorithm="fifo",
    )
    first = Passenger("Иван", 1, 5, 0)
    second = Passenger("Олег", 1, 6, 0)

    activate_requests([first, second], current_time=0)

    assign_requests([first], [elevator])
    process_stop(elevator)

    assert elevator.passengers == [first]
    assert elevator.assigned_requests == []
    assert first.status == Passenger_Status.GOING

    assign_requests([second], [elevator])

    assert second.assigned_elevator_id == elevator.id
    assert elevator.assigned_requests == [second]


def test_elevator_boards_multiple_passengers():
    elevator = Elevator(
        id=1,
        speed=1,
        type=Elevator_type.BASIC,
        capacity=2,
        position=1,
        algorithm="fifo",
    )
    passengers = [
        Passenger("Иван", 1, 5, 0),
        Passenger("Олег", 1, 6, 0),
        Passenger("Антон", 1, 7, 0),
    ]

    activate_requests(passengers, current_time=0)
    assign_requests(passengers, [elevator])
    process_stop(elevator)

    assert elevator.passengers == passengers[:2]
    assert elevator.assigned_requests == []
    assert passengers[0].status == Passenger_Status.GOING
    assert passengers[1].status == Passenger_Status.GOING
    assert passengers[2].status == Passenger_Status.WAITING
    assert passengers[2].assigned_elevator_id is None


def test_repeated_assignment_does_not_duplicate_requests():
    elevator = Elevator(
        id=1,
        speed=1,
        type=Elevator_type.BASIC,
        capacity=3,
        position=1,
        algorithm="fifo",
    )
    passenger = Passenger("Иван", 1, 5, 0)
    activate_requests([passenger], current_time=0)

    assign_requests([passenger], [elevator])
    assign_requests([passenger], [elevator])

    assert elevator.assigned_requests == [passenger]
    assert passenger.assigned_elevator_id == elevator.id


def test_run_simulation_picks_up_and_delivers_passenger():
    elevator = Elevator(1, 1, Elevator_type.BASIC, 2, 1, "fifo")
    passenger = Passenger("Иван", 3, 5, 0)

    assert run_simulation([elevator], [passenger]) == 4
    assert passenger.status == Passenger_Status.ARRIVED
    assert elevator.position == 5
    assert elevator.passengers == []
    assert elevator.assigned_requests == []


def test_run_simulation_waits_for_future_request_on_current_floor():
    elevator = Elevator(1, 1, Elevator_type.BASIC, 2, 1, "fifo")
    passenger = Passenger("Анна", 1, 3, 5)

    assert run_simulation([elevator], [passenger]) == 7
    assert passenger.status == Passenger_Status.ARRIVED


def test_run_simulation_moves_lifts_during_the_same_seconds():
    elevators = [
        Elevator(1, 1, Elevator_type.BASIC, 1, 1, "fifo"),
        Elevator(2, 1, Elevator_type.BASIC, 1, 5, "fifo"),
    ]
    passengers = [Passenger("Иван", 1, 3, 0), Passenger("Анна", 5, 3, 0)]

    assert run_simulation(elevators, passengers) == 2
    assert all(p.status == Passenger_Status.ARRIVED for p in passengers)


def test_run_simulation_finishes_immediately_without_passengers():
    assert run_simulation([], []) == 0


def test_run_simulation_requires_elevator_when_passengers_are_present():
    with pytest.raises(ValueError, match="хотя бы один лифт"):
        run_simulation([], [Passenger("Иван", 1, 2, 0)])


def test_run_simulation_rejects_unknown_algorithm():
    elevator = Elevator(1, 1, Elevator_type.BASIC, 2, 1, "unknown")

    with pytest.raises(ValueError, match="unknown"):
        run_simulation([elevator], [Passenger("Иван", 1, 2, 0)])


@pytest.mark.parametrize(
    "algorithm, expected_time",
    [("fifo", 10), ("direction", 6)],
)
def test_run_simulation_pickup_on_the_way(algorithm, expected_time):
    elevator = Elevator(1, 1, Elevator_type.BASIC, 2, 1, algorithm)
    passengers = [
        Passenger("Иван", 1, 5, 0),
        Passenger("Анна", 3, 7, 2),
    ]

    assert run_simulation([elevator], passengers) == expected_time
    assert all(p.status == Passenger_Status.ARRIVED for p in passengers)
