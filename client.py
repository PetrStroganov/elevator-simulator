from math import isfinite
from models import Elevator, Elevator_type, Passenger


def read_number(prompt, number_type=int, minimum=0, maximum=None):
    """Запрашивает число и повторяет ввод при ошибке.

    Args:
        prompt (str): Приглашение к вводу.
        number_type (type): Тип числа: int или float.
        minimum (int | float): Минимальное допустимое значение.
        maximum (int | float | None): Максимум или None без ограничения.

    Returns:
        int | float: Число указанного типа в допустимом диапазоне.
    """
    while True:
        try:
            try:
                value = number_type(input(prompt))
            except ValueError:
                raise ValueError(
                    "Введите число в правильном формате."
                ) from None

            if number_type == float and not isfinite(value):
                raise ValueError("Число должно быть конечным.")

            if value < minimum:
                raise ValueError(
                    f"Значение должно быть не меньше {minimum}."
                )

            if maximum is not None and value > maximum:
                raise ValueError(
                    f"Значение должно быть не больше {maximum}."
                )

        except ValueError as error:
            print(error)
        else:
            return value


def read_elevators(floors):
    """Запрашивает параметры лифтов с проверкой ввода.

    Args:
        floors (int): Количество этажей в здании.

    Returns:
        list[Elevator]: Созданные лифты.
    """
    count = read_number("Количество лифтов: ", minimum=1)
    elevators = []

    for elevator_id in range(1, count + 1):
        print(f"\nЛифт {elevator_id}")

        while True:
            try:
                speed = read_number(
                    "Скорость, этажей/с: ", number_type=float
                )
                if speed <= 0:
                    raise ValueError("Скорость должна быть больше нуля.")
            except ValueError as error:
                print(error)
            else:
                break

        capacity = read_number("Вместимость: ", minimum=1)

        type_choice = read_number(
            "Тип: 1 — пассажирский, 2 — грузовой: ",
            minimum=1,
            maximum=2,
        )
        if type_choice == 1:
            elevator_type = Elevator_type.BASIC
        else:
            elevator_type = Elevator_type.STRONG

        position = read_number(
            "Начальный этаж: ", minimum=1, maximum=floors
        )

        algorithm_choice = read_number(
            "Алгоритм: 1 — по очереди, 2 — по направлению: ",
            minimum=1,
            maximum=2,
        )
        if algorithm_choice == 1:
            algorithm = "fifo"
        else:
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
    """Запрашивает пассажиров с проверкой введённых данных.

    Args:
        floors (int): Количество этажей в здании.

    Returns:
        list[Passenger]: Созданные пассажиры с уникальными именами.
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
            try:
                name = input("Имя или идентификатор: ").strip()

                if not name:
                    raise ValueError(
                        "Идентификатор не должен быть пустым."
                    )

                if name in names:
                    raise ValueError(
                        "Такой идентификатор уже используется."
                    )

            except ValueError as error:
                print(error)
            else:
                break

        start_floor = read_number(
            "Этаж отправления: ", minimum=1, maximum=floors
        )

        while True:
            try:
                end_floor = read_number(
                    "Этаж назначения: ", minimum=1, maximum=floors
                )

                if end_floor == start_floor:
                    raise ValueError(
                        "Этажи отправления и назначения должны различаться."
                    )

            except ValueError as error:
                print(error)
            else:
                break

        appear_time = read_number(
            "Время появления, с: ", number_type=float
        )

        passengers.append(
            Passenger(name, start_floor, end_floor, appear_time)
        )
        names.add(name)

    return passengers


def read_settings():
    """Запрашивает исходные настройки моделирования.

    Returns:
        tuple[list[Elevator], list[Passenger], int]: Лифты, пассажиры
            и интервал вывода состояния в модельных секундах.
    """
    floors = read_number("Количество этажей: ", minimum=1)
    elevators = read_elevators(floors)
    passengers = read_passengers(floors)
    interval = read_number(
        "\nИнтервал вывода, с (например, 1 или 60): ", minimum=1
    )

    return elevators, passengers, interval
