from math import isclose
from models import Direction, Elevator_Status


def step_in_1_second(elevator, target_floor):
    """
    Перемещает лифт к целевому этажу за одну секунду.

    :param elevator: Лифт, который нужно переместить
    :type elevator: Elevator
    :param target_floor: Этаж, на котором нужно остановиться
    :type target_floor: int or float
    :returns: True, если лифт достиг цели, иначе False
    :rtype: bool
    """
    speed = elevator.speed
    difference = target_floor - elevator.position
    distance = abs(difference)
    reached = distance <= speed or isclose(distance, speed)
    if reached:
        elevator.position = target_floor
        elevator.status = Elevator_Status.STOP
        elevator.direction = Direction.STAND
        return True
    elevator.status = Elevator_Status.MOVE
    if difference > 0:
        elevator.direction = Direction.UP
        elevator.position = elevator.position + speed
    else:
        elevator.direction = Direction.DOWN
        elevator.position = elevator.position - speed
    return False