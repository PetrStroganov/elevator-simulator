import pytest
from models import Passenger, Elevator, Passenger_Status, Direction, Elevator_Status, Elevator_type
from movement import step_in_1_second


def test_step_up_fractional_speed():
    lift = Elevator(1, 0.5, Elevator_type.BASIC, 2, 1, "default")
    assert lift.passengers == []
    assert step_in_1_second(lift, 3) is False
    assert lift.position == 1.5
    assert lift.status == Elevator_Status.MOVE
    assert lift.direction == Direction.UP


def test_step_down():
    lift = Elevator(1, 2, Elevator_type.BASIC, 2, 5, "default")
    assert step_in_1_second(lift, 1) is False
    assert lift.position == 3
    assert lift.status == Elevator_Status.MOVE
    assert lift.direction == Direction.DOWN


def test_step_no_overshoot():
    up = Elevator(1, 5, Elevator_type.BASIC, 2, 1, "default")
    assert step_in_1_second(up, 3) is True
    assert up.position == 3
    assert up.status == Elevator_Status.STOP
    assert up.direction == Direction.STAND
    down = Elevator(2, 5, Elevator_type.BASIC, 2, 6, "default")
    assert step_in_1_second(down, 4) is True
    assert down.position == 4


def test_step_already_at_target():
    lift = Elevator(1, 1, Elevator_type.BASIC, 2, 4, "default")
    assert step_in_1_second(lift, 4) is True
    assert lift.position == 4
    assert lift.status == Elevator_Status.STOP
    assert lift.direction == Direction.STAND


def test_step_exact_arrival_with_fractions():
    slow = Elevator(1, 0.5, Elevator_type.BASIC, 2, 1, "default")
    assert [step_in_1_second(slow, 3) for _ in range(4)] == [False, False, False, True]
    assert slow.position == 3
    tiny = Elevator(2, 0.1, Elevator_type.BASIC, 2, 1, "default")
    steps = 1
    while not step_in_1_second(tiny, 2):
        steps += 1
        assert steps < 100
    assert steps == 10
    assert tiny.position == 2


def test_step_different_speeds():
    slow = Elevator(1, 1, Elevator_type.BASIC, 2, 1, "default")
    fast = Elevator(2, 3, Elevator_type.BASIC, 2, 1, "default")
    for _ in range(2):
        step_in_1_second(slow, 10)
        step_in_1_second(fast, 10)
    assert slow.position == 3
    assert fast.position == 7


def test_step_wrong_target():
    lift = Elevator(1, 1, Elevator_type.BASIC, 2, 1, "default")
    with pytest.raises(TypeError):
        step_in_1_second(lift, None)
    with pytest.raises(TypeError):
        step_in_1_second(lift, "3")
    assert lift.position == 1


@pytest.mark.parametrize(
    "start, target, speed, seconds",
    [(1, 2, 0.2, 5), (5, 4, 0.1, 10)],
)
def test_step_decimal_speed(start, target, speed, seconds):
    lift = Elevator(1, speed, Elevator_type.BASIC, 2, start, "default")
    for _ in range(seconds - 1):
        assert step_in_1_second(lift, target) is False
    assert step_in_1_second(lift, target) is True
    assert lift.position == target
    assert lift.status == Elevator_Status.STOP


def test_lift_picks_up_and_delivers_two_passengers():
    lift = Elevator(1, 1, Elevator_type.BASIC, 2, 1, "fifo")
    first = Passenger("Иван", 3, 5, 0, Passenger_Status.WAITING, 1)
    second = Passenger("Олег", 3, 7, 1, assigned_elevator_id=1)
    assert step_in_1_second(lift, 3) is False
    assert lift.board(first) is False
    assert second.status == Passenger_Status.PENDING
    second.status = Passenger_Status.WAITING
    assert step_in_1_second(lift, 3) is True
    assert lift.board(first) is True
    assert lift.board(second) is True
    assert lift.passengers == [first, second]
    assert step_in_1_second(lift, 5) is False
    assert step_in_1_second(lift, 5) is True
    assert lift.go_out(5) == [first]
    assert first.status == Passenger_Status.ARRIVED
    assert lift.passengers == [second]
    assert step_in_1_second(lift, 7) is False
    assert step_in_1_second(lift, 7) is True
    assert lift.go_out(7) == [second]
    assert second.status == Passenger_Status.ARRIVED
    assert lift.passengers == []
    assert lift.next_direction == Direction.STAND