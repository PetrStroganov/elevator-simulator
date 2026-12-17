import pytest

from models import Elevator, ElevatorType, Passenger, PassengerStatus
from simulation import (
    activate_requests,
    assign_requests,
    process_stop,
    run_simulation,
)


def test_passenger_appears_at_arrival_time():
    passenger = Passenger("Иван", 1, 5, 10)

    activate_requests([passenger], current_time=10)

    assert passenger.status == PassengerStatus.WAITING


def test_passenger_does_not_appear_early():
    passenger = Passenger("Иван", 1, 5, 15)

    activate_requests([passenger], current_time=10)

    assert passenger.status == PassengerStatus.PENDING


def test_going_passenger_keeps_status():
    passenger = Passenger("Иван", 1, 5, 10)
    passenger.status = PassengerStatus.GOING

    activate_requests([passenger], current_time=15)

    assert passenger.status == PassengerStatus.GOING


def test_elevator_boards_multiple_passengers():
    elevator = Elevator(
        id=1,
        speed=1,
        type=ElevatorType.BASIC,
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
    assert passengers[0].status == PassengerStatus.GOING
    assert passengers[1].status == PassengerStatus.GOING
    assert passengers[2].status == PassengerStatus.WAITING
    assert passengers[2].assigned_elevator_id is None


def test_repeated_assignment_does_not_duplicate_requests():
    elevator = Elevator(
        id=1,
        speed=1,
        type=ElevatorType.BASIC,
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
    elevator = Elevator(1, 1, ElevatorType.BASIC, 2, 1, "fifo")
    passenger = Passenger("Иван", 3, 5, 0)

    assert run_simulation([elevator], [passenger]) == 4
    assert passenger.status == PassengerStatus.ARRIVED
    assert elevator.position == 5
    assert elevator.passengers == []
    assert elevator.assigned_requests == []


def test_run_simulation_moves_lifts_during_the_same_seconds():
    elevators = [
        Elevator(1, 1, ElevatorType.BASIC, 1, 1, "fifo"),
        Elevator(2, 1, ElevatorType.BASIC, 1, 5, "fifo"),
    ]
    passengers = [Passenger("Иван", 1, 3, 0), Passenger("Анна", 5, 3, 0)]

    assert run_simulation(elevators, passengers) == 2
    assert all(p.status == PassengerStatus.ARRIVED for p in passengers)


def test_run_simulation_finishes_immediately_without_passengers():
    assert run_simulation([], []) == 0


def test_fifo_pickup_on_the_way():
    elevator = Elevator(1, 1, ElevatorType.BASIC, 2, 1, "fifo")
    passengers = [
        Passenger("Иван", 1, 5, 0),
        Passenger("Анна", 3, 7, 2),
    ]

    assert run_simulation([elevator], passengers) == 10


def test_direction_pickup_on_the_way():
    elevator = Elevator(1, 1, ElevatorType.BASIC, 2, 1, "direction")
    passengers = [
        Passenger("Иван", 1, 5, 0),
        Passenger("Анна", 3, 7, 2),
    ]

    assert run_simulation([elevator], passengers) == 6


def test_invalid_interval():
    with pytest.raises(ValueError):
        run_simulation([], [], interval=0)


def test_simulation_logging():
    elevator = Elevator(1, 1, ElevatorType.BASIC, 2, 1, "fifo")
    passenger = Passenger("Иван", 1, 5, 0)
    times = []

    def save_time(current_time, elevators):
        times.append(current_time)

    run_simulation(
        [elevator], [passenger], interval=2, on_tick=save_time
    )

    assert times == [0, 2, 4]
