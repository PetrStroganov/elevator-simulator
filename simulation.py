from algorithms import STOP_SELECTORS
from models import Elevator_Status, Passenger_Status, Direction
from movement import step_in_1_second


def activate_requests(passengers, current_time):
    """Переводит появившихся пассажиров в состояние ожидания.

    Args:
        passengers: Список объектов Passenger, изменяемых функцией.
        current_time: Текущее модельное время в секундах.

    Returns:
        None.
    """
    for passenger in passengers:
        if (
                passenger.status == Passenger_Status.PENDING
                and passenger.appear_time <= current_time
        ):
            passenger.status = Passenger_Status.WAITING


def assign_requests(passengers, elevators):
    """Назначает ожидающих пассажиров подходящим лифтам.

    Под каждую назначенную заявку резервируется одно место.
    Лифт с заявками или пассажирами получает дополнительные вызовы
    только в том же направлении и впереди своего текущего положения.

    Args:
        passengers: Список объектов Passenger.
        elevators: Список объектов Elevator с уникальными id.

    Returns:
        None. Назначения записываются в объекты пассажиров и лифтов.
    """
    for passenger in sorted(passengers, key=lambda p: p.appear_time):
        if passenger.status != Passenger_Status.WAITING:
            continue

        if passenger.assigned_elevator_id is not None:
            continue

        suitable_elevators = []

        for elevator in elevators:
            reserved_places = (
                    len(elevator.passengers)
                    + len(elevator.assigned_requests)
            )

            if reserved_places >= elevator.capacity:
                continue

            route_direction = elevator.next_direction

            if (
                    route_direction == Direction.STAND
                    and elevator.assigned_requests
            ):
                route_direction = elevator.assigned_requests[0].direction

            if route_direction != Direction.STAND:
                if passenger.direction != route_direction:
                    continue

                distance_to_pickup = (
                        passenger.start_floor - elevator.position
                )

                if distance_to_pickup * route_direction.value < 0:
                    continue

            suitable_elevators.append(elevator)

        if not suitable_elevators:
            continue

        selected_elevator = min(
            suitable_elevators,
            key=lambda e: (
                abs(e.position - passenger.start_floor),
                e.id,
            ),
        )

        selected_elevator.assigned_requests.append(passenger)
        passenger.assigned_elevator_id = selected_elevator.id


def process_stop(elevator):
    """Высаживает и сажает пассажиров на текущем этаже.

    Args:
        elevator: Остановившийся лифт на этаже.

    Returns:
        None. Изменяет списки пассажиров и назначенных заявок.
    """
    if elevator.status != Elevator_Status.STOP:
        return

    if elevator.position != int(elevator.position):
        return

    elevator.go_out(elevator.position)

    for passenger in elevator.assigned_requests.copy():
        if passenger.assigned_elevator_id != elevator.id:
            continue

        if (
                elevator.algorithm == "fifo"
                and passenger.start_floor != elevator.position
        ):
            break

        if elevator.board(passenger):
            elevator.assigned_requests.remove(passenger)


def _advance_elevator(elevator):
    """Обрабатывает остановку и обновляет лифт за модельную секунду.

    Args:
        elevator: Лифт с выбранным алгоритмом движения.
    """
    choose_stop = STOP_SELECTORS[elevator.algorithm]
    target_floor = choose_stop(elevator)

    if target_floor is None:
        return

    if elevator.position == target_floor:
        step_in_1_second(elevator, target_floor)
        process_stop(elevator)
        target_floor = choose_stop(elevator)

    if target_floor is not None and step_in_1_second(elevator, target_floor):
        process_stop(elevator)


def run_simulation(elevators, passengers, *, interval=1, on_tick=None):
    """Моделирует работу лифтов до доставки всех пассажиров.

    Args:
        elevators: Список лифтов с алгоритмами "fifo" или "direction".
        passengers: Список пассажиров с заданным временем появления.
        interval: Интервал вывода в целых секундах.
        on_tick: Функция, принимающая модельное время и список лифтов.
            Если передана, вызывается в начале и через каждый интервал.

    Returns:
        Модельное время в секундах до последней высадки.

    Raises:
        ValueError: Если задан неверный интервал, неизвестный алгоритм
            или есть пассажиры, но нет лифтов.
    """
    if type(interval) is not int or interval < 1:
        raise ValueError("Интервал вывода должен быть целым числом от 1")

    if passengers and not elevators:
        raise ValueError("Для перевозки пассажиров нужен хотя бы один лифт")

    for elevator in elevators:
        if elevator.algorithm not in STOP_SELECTORS:
            raise ValueError(f"Неизвестный алгоритм: {elevator.algorithm!r}")

    current_time = 0
    if on_tick is not None:
        on_tick(current_time, elevators)

    while any(p.status != Passenger_Status.ARRIVED for p in passengers):
        activate_requests(passengers, current_time)
        assign_requests(passengers, elevators)

        for elevator in elevators:
            _advance_elevator(elevator)

        current_time += 1
        if on_tick is not None and current_time % interval == 0:
            on_tick(current_time, elevators)

    return current_time
