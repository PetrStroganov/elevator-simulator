import pytest
from models import Passenger, Elevator, Passenger_Status, Direction, Elevator_Status, Elevator_type


def test_negative_capacity():
    with pytest.raises(ValueError):
        Elevator(1, 1, Elevator_type.BASIC, -1, 1, "default")


def test_negative_speed():
    with pytest.raises(ValueError):
        Elevator(1, -1, Elevator_type.BASIC, 5, 1, "default")


def test_elevator_data():
    lift = Elevator(1, 1, Elevator_type.BASIC, 5, 1, "default")
    assert lift.id == 1
    assert lift.speed == 1
    assert lift.type == Elevator_type.BASIC
    assert lift.capacity == 5
    assert lift.position == 1
    assert lift.algorithm == "default"
    assert lift.status == Elevator_Status.STOP
    assert lift.direction == Direction.STAND
    assert lift.next_direction == Direction.STAND
    assert lift.passengers == []


def test_passenger_data():
    Nikita = Passenger("Nikita", 1, 42, 4)
    assert Nikita.name == "Nikita"
    assert Nikita.start_floor == 1
    assert Nikita.end_floor == 42
    assert Nikita.appear_time == 4
    assert Nikita.status == Passenger_Status.PENDING
    assert Nikita.assigned_elevator_id is None


def test_same_floors():
    with pytest.raises(ValueError):
        Passenger("Nikita", 3, 3, 0)


def test_board_capacity():
    lift = Elevator(1, 1, Elevator_type.BASIC, 2, 1, "default")
    first = Passenger("first", 1, 5, 0, Passenger_Status.WAITING, 1)
    second = Passenger("second", 1, 5, 0, Passenger_Status.WAITING, 1)
    third = Passenger("third", 1, 5, 0, Passenger_Status.WAITING, 1)
    assert lift.has_space()
    assert lift.board(first) is True
    assert lift.board(second) is True
    assert not lift.has_space()
    assert lift.board(third) is False
    assert lift.passengers == [first, second]
    assert first.status == Passenger_Status.GOING
    assert third.status == Passenger_Status.WAITING


def test_board_rejects_passenger_before_appearance():
    lift = Elevator(1, 1, Elevator_type.BASIC, 2, 1, "default")
    passenger = Passenger("pending", 1, 5, 10, assigned_elevator_id=1)
    assert lift.board(passenger) is False
    assert passenger.status == Passenger_Status.PENDING
    assert lift.passengers == []


def test_board_refusals():
    lift = Elevator(1, 1, Elevator_type.BASIC, 5, 1, "default")
    other_lift = Passenger("other_lift", 1, 5, 0, Passenger_Status.WAITING, 2)
    not_assigned = Passenger("not_assigned", 1, 5, 0, Passenger_Status.WAITING)
    wrong_floor = Passenger("wrong_floor", 3, 7, 0, Passenger_Status.WAITING, 1)
    going = Passenger("going", 1, 5, 0, status=Passenger_Status.GOING, assigned_elevator_id=1)
    arrived = Passenger("arrived", 1, 5, 0, status=Passenger_Status.ARRIVED, assigned_elevator_id=1)
    assert lift.board(other_lift) is False
    assert lift.board(not_assigned) is False
    assert lift.board(wrong_floor) is False
    assert lift.board(going) is False
    assert lift.board(arrived) is False
    assert lift.passengers == []
    lift.status = Elevator_Status.MOVE
    Nikita = Passenger("Nikita", 1, 5, 0, Passenger_Status.WAITING, 1)
    assert lift.board(Nikita) is False
    assert lift.passengers == []


def test_board_direction():
    assert Passenger("up", 1, 5, 0).direction == Direction.UP
    assert Passenger("down", 5, 1, 0).direction == Direction.DOWN
    lift = Elevator(1, 1, Elevator_type.BASIC, 3, 1, "default")
    up = Passenger("up", 1, 5, 0, Passenger_Status.WAITING, 1)
    same = Passenger("same", 1, 9, 0, Passenger_Status.WAITING, 1)
    down = Passenger("down", 1, 0, 0, Passenger_Status.WAITING, 1)
    assert lift.next_direction == Direction.STAND
    assert lift.board(up) is True
    assert lift.next_direction == Direction.UP
    assert lift.board(down) is False
    assert lift.board(same) is True
    assert down.status == Passenger_Status.WAITING


def test_go_out():
    lift = Elevator(1, 1, Elevator_type.BASIC, 3, 1, "default")
    near = Passenger("near", 1, 5, 0, Passenger_Status.WAITING, 1)
    far = Passenger("far", 1, 7, 0, Passenger_Status.WAITING, 1)
    outsider = Passenger("outsider", 1, 7, 0, Passenger_Status.WAITING, 1)
    lift.board(near)
    lift.board(far)
    lift.position = 5
    assert lift.go_out(5) == [near]
    assert near.status == Passenger_Status.ARRIVED
    assert far.status == Passenger_Status.GOING
    assert lift.passengers == [far]
    assert lift.next_direction == Direction.UP
    lift.position = 7
    assert lift.go_out(7) == [far]
    assert lift.passengers == []
    assert lift.next_direction == Direction.STAND
    assert outsider.status == Passenger_Status.WAITING


def test_go_out_refusals():
    lift = Elevator(1, 1, Elevator_type.BASIC, 2, 1, "default")
    Nikita = Passenger("Nikita", 1, 5, 0, Passenger_Status.WAITING, 1)
    lift.board(Nikita)
    assert lift.go_out(5) == []
    assert Nikita.status == Passenger_Status.GOING
    lift.position = 5
    lift.status = Elevator_Status.MOVE
    assert lift.go_out(5) == []
    assert lift.passengers == [Nikita]
    lift.status = Elevator_Status.STOP
    assert lift.go_out(5) == [Nikita]