from models import Direction, Passenger_Status


DIRECTIONS = {
    Direction.UP: "вверх",
    Direction.DOWN: "вниз",
    Direction.STAND: "стоит",
}


def print_state(current_time, elevators):
    """Выводит текущее состояние лифтов.

    Args:
        current_time: Модельное время в секундах.
        elevators: Список объектов Elevator.

    Returns:
        None.
    """
    print(f"\nВремя: {current_time} с")

    for elevator in elevators:
        print(
            f"Лифт {elevator.id}: этаж {elevator.position:g}, "
            f"{elevator.status.value}, "
            f"направление: {DIRECTIONS[elevator.direction]}, "
            f"загрузка: {len(elevator.passengers)}/{elevator.capacity}, "
            f"назначено заявок: {len(elevator.assigned_requests)}"
        )


def print_results(passengers, total_time):
    """Выводит состояния пассажиров и общее время обслуживания.

    Args:
        passengers: Список объектов Passenger.
        total_time: Продолжительность моделирования в секундах.

    Returns:
        None.
    """
    print("\nИтоги моделирования")
    arrived = 0

    for passenger in passengers:
        if passenger.status == Passenger_Status.ARRIVED:
            arrived += 1

        print(
            f"{passenger.name}: "
            f"{passenger.start_floor} -> {passenger.end_floor}, "
            f"{passenger.status.value}"
        )

    print(f"Доставлено пассажиров: {arrived}/{len(passengers)}")
    print(f"Общее время обслуживания: {total_time} с")
