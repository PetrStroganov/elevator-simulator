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