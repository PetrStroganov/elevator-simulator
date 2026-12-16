from algorithms import STOP_SELECTORS
from client import read_settings
from models import Direction, Elevator_Status, Passenger_Status
from output import print_results, print_state
from simulation import activate_requests, assign_requests, process_stop


def move_to_stop(elevator, target_floor):
    """Перемещает лифт к выбранной остановке за одну секунду.

    Args:
        elevator: Объект Elevator с положительной скоростью.
        target_floor: Целевой этаж или None, если задач нет.

    Returns:
        None.
    """
    if target_floor is None:
        elevator.status = Elevator_Status.STOP
        elevator.direction = Direction.STAND
        return

    difference = target_floor - elevator.position

    if abs(difference) <= elevator.speed:
        elevator.position = target_floor
        elevator.status = Elevator_Status.STOP
        elevator.direction = Direction.STAND
        return

    elevator.status = Elevator_Status.MOVE

    if difference > 0:
        elevator.direction = Direction.UP
        elevator.position += elevator.speed
    else:
        elevator.direction = Direction.DOWN
        elevator.position -= elevator.speed


def run_simulation(elevators, passengers, interval=1, on_update=None):
    """Соединяет готовые функции в цикл моделирования.

    Args:
        elevators: Список объектов Elevator с уникальными id.
        passengers: Список объектов Passenger.
        interval: Интервал вывода в целых секундах.
        on_update: Функция вывода с аргументами time и elevators 
            или None для запуска без промежуточного вывода.

    Returns:
        int: Общее модельное время в секундах.

    Raises:
        ValueError: Если интервал недопустим, нет нужных лифтов
            или указан неизвестный алгоритм.
    """
    if type(interval) is not int or interval < 1:
        raise ValueError(
            "Интервал должен быть целым положительным числом."
        )

    if passengers and not elevators:
        raise ValueError(
            "Для перевозки пассажиров нужен хотя бы один лифт."
        )

    for elevator in elevators:
        if elevator.algorithm not in STOP_SELECTORS:
            raise ValueError(
                f"Неизвестный алгоритм: {elevator.algorithm}"
            )

    current_time = 0

    while True:
        activate_requests(passengers, current_time)

        for elevator in elevators:
            process_stop(elevator)

        assign_requests(passengers, elevators)

        for elevator in elevators:
            process_stop(elevator)

        finished = all(
            passenger.status == Passenger_Status.ARRIVED
            for passenger in passengers
        )

        if on_update is not None:
            if current_time % interval == 0 or finished:
                on_update(current_time, elevators)

        if finished:
            return current_time

        for elevator in elevators:
            select_stop = STOP_SELECTORS[elevator.algorithm]
            target_floor = select_stop(elevator)
            move_to_stop(elevator, target_floor)

        current_time += 1


def main():
    """Запускает программу и обрабатывает ошибки выполнения.

    Returns:
        None: Состояния, результаты и сообщения выводятся в консоль.
    """
    try:
        elevators, passengers, interval = read_settings()
        total_time = run_simulation(
            elevators,
            passengers,
            interval,
            print_state,
        )
        print_results(passengers, total_time)
    except (EOFError, KeyboardInterrupt):
        print("\nПрограмма остановлена пользователем.")
    except (ValueError, RuntimeError) as error:
        print(f"\nОшибка моделирования: {error}")
    except Exception as error:
        print("\nПроизошла непредвиденная ошибка.")

        
if __name__ == "__main__":
    main()
