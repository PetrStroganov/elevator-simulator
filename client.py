from math import isfinite

from models import Elevator, Elevator_type, Passenger


def read_number(prompt, number_type=int, minimum=0, maximum=None):
    """Запрашивает число и повторяет ввод при ошибке.

    Args:
        prompt: Приглашение к вводу.
        number_type: Тип числа: int или float.
        minimum: Минимальное допустимое значение.
        maximum: Максимальное значение или None.

    Returns:
        Введённое число.
    """
    while True:
        try:
            value = number_type(input(prompt))
        except ValueError:
            print("Введите число в правильном формате.")
            continue

        if number_type == float and not isfinite(value):
            print("Число должно быть конечным.")
        elif value < minimum:
            print(f"Значение должно быть не меньше {minimum}.")
        elif maximum is not None and value > maximum:
            print(f"Значение должно быть не больше {maximum}.")
        else:
            return value


def read_elevators(floors):
    """Запрашивает параметры лифтов.

    Args:
        floors: Количество этажей в здании.

    Returns:
        Список объектов Elevator.
    """
    count = read_number("Количество лифтов: ", minimum=1)
    elevators = []

    for elevator_id in range(1, count + 1):
        print(f"\nЛифт {elevator_id}")

        while True:
            speed = read_number(
                "Скорость, этажей/с: ", number_type=float
            )
            if speed > 0:
                break
            print("Скорость должна быть больше нуля.")

        capacity = read_number("Вместимость: ", minimum=1)
        type_number = read_number(
            "Тип: 1 — пассажирский, 2 — грузовой: ",
            minimum=1,
            maximum=2,
        )
        position = read_number(
            "Начальный этаж: ", minimum=1, maximum=floors
        )
        algorithm_number = read_number(
            "Алгоритм: 1 — по очереди, 2 — по направлению: ",
            minimum=1,
            maximum=2,
        )

        elevator_type = Elevator_type.BASIC
        if type_number == 2:
            elevator_type = Elevator_type.STRONG

        algorithm = "fifo"
        if algorithm_number == 2:
            algorithm = "direction"

        elevators.append(
            Elevator(
                id=elevator_id,
                speed=speed,
                type=elevator_type,
                capacity=capacity,
                position=position,
                algorithm=algorithm,
            )
        )

    return elevators


def read_passengers(floors):
    """Запрашивает пассажиров, не допуская повторения идентификаторов.

    Args:
        floors: Количество этажей в здании.

    Returns:
        Список объектов Passenger.
    """
    maximum = None
    if floors == 1:
        print("В здании один этаж, поездки не требуются.")
        maximum = 0

    count = read_number("Количество пассажиров: ", maximum=maximum)
    passengers = []
    names = set()

    for number in range(1, count + 1):
        print(f"\nПассажир {number}")

        while True:
            name = input("Имя или идентификатор: ").strip()
            if not name:
                print("Идентификатор не должен быть пустым.")
            elif name in names:
                print("Такой идентификатор уже используется.")
            else:
                break

        start_floor = read_number(
            "Этаж отправления: ", minimum=1, maximum=floors
        )

        while True:
            end_floor = read_number(
                "Этаж назначения: ", minimum=1, maximum=floors
            )
            if end_floor != start_floor:
                break
            print("Этажи отправления и назначения должны различаться.")

        appear_time = read_number(
            "Время появления, с: ", number_type=float
        )
        passengers.append(
            Passenger(name, start_floor, end_floor, appear_time)
        )
        names.add(name)

    return passengers


def read_settings():
    """Запрашивает настройки моделирования.

    Returns:
        Кортеж из списка лифтов, списка пассажиров и интервала вывода.
    """
    floors = read_number("Количество этажей: ", minimum=1)
    elevators = read_elevators(floors)
    passengers = read_passengers(floors)
    interval = read_number(
        "\nИнтервал вывода, с (например, 1 или 60): ", minimum=1
    )
    return elevators, passengers, interval
