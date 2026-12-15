def choose_fifo_stop(elevator):
    """Выбирает следующий этаж лифта для обслуживания по очереди.

    Args:
        elevator: Лифт с пассажирами в кабине и очередью назначенных заявок.

    Returns:
        Этаж назначения первого пассажира в кабине, этаж посадки первого
        ожидающего пассажира или None, если у лифта нет заявок.
    """
    if elevator.passengers:
        return elevator.passengers[0].end_floor

    if elevator.assigned_requests:
        return elevator.assigned_requests[0].start_floor

    return None


def choose_direction_stop(elevator):
    """Выбирает ближайшую подходящую остановку.

    Args:
        elevator: Лифт с пассажирами и назначенными ему заявками.

    Returns:
        Этаж следующей остановки или None, если заявок нет.
    """
    if not elevator.passengers:
        if not elevator.assigned_requests:
            return None

        nearest_request = min(
            elevator.assigned_requests,
            key=lambda p: abs(p.start_floor - elevator.position),
        )
        return nearest_request.start_floor

    direction = elevator.passengers[0].direction
    stops = [passenger.end_floor for passenger in elevator.passengers]

    if elevator.has_space():
        for passenger in elevator.assigned_requests:
            distance = passenger.start_floor - elevator.position
            if (
                    passenger.direction == direction
                    and distance * direction.value >= 0
            ):
                stops.append(passenger.start_floor)

    return min(stops, key=lambda floor: abs(floor - elevator.position))


STOP_SELECTORS = {
    "fifo": choose_fifo_stop,
    "direction": choose_direction_stop,
}
