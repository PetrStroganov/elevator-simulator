from models import Passenger, Elevator, Passenger_Status, Direction, Elevator_Status, Elevator_type


def step_in_1_second(elevator, target_floor):
    difference = target_floor - elevator.position
    if abs(difference) <= elevator.speed:
        elevator.position = target_floor
        elevator.status = Elevator_Status.STOP
        elevator.direction = Direction.STAND
        return True
    elevator.status = Elevator_Status.MOVE
    if difference > 0:
        elevator.direction = Direction.UP
        elevator.position += elevator.speed
    else:
        elevator.direction = Direction.DOWN
        elevator.position -= elevator.speed
    return False

