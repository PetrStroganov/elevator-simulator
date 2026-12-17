from dataclasses import dataclass, field
from enum import Enum
import math


class PassengerStatus(Enum):
    """Состояние пассажира."""

    PENDING = 'Ждет время своего появления'
    WAITING = 'Ждёт'
    GOING = 'Едет'
    ARRIVED = 'Приехал'


class ElevatorType(Enum):
    """Тип лифта."""

    BASIC = "Обычный"
    STRONG = "Грузовой"


class ElevatorStatus(Enum):
    """Состояние лифта."""

    STOP = "На месте"
    MOVE = "В движении"


class Direction(Enum):
    """Направление движения."""

    UP = 1
    DOWN = -1
    STAND = 0


@dataclass
class Passenger:
    """
    Пассажир, который вызывает лифт.

    :param name: Имя пассажира
    :type name: str
    :param start_floor: Этаж отправления
    :type start_floor: int
    :param end_floor: Этаж назначения
    :type end_floor: int
    :param appear_time: Время появления пассажира в секундах
    :type appear_time: int or float
    :param status: Состояние пассажира
    :type status: PassengerStatus
    :param assigned_elevator_id: Номер лифта, назначенного пассажиру
    :type assigned_elevator_id: int or None
    :raises ValueError: Если имя пассажира пустое, этажи отправления
        и назначения совпадают, время появления отрицательное
        или не является конечным числом.
    """

    name: str
    start_floor: int
    end_floor: int
    appear_time: float
    status: PassengerStatus = PassengerStatus.PENDING
    assigned_elevator_id: int | None = None

    def __post_init__(self):
        """Проверяет корректность параметров пассажира.

        Raises:
            ValueError: Если параметры пассажира некорректны.
        """
        if not self.name.strip():
            raise ValueError("Имя пассажира не может быть пустым")

        if self.start_floor == self.end_floor:
            raise ValueError("Этаж отправления и назначения совпадают")

        if not math.isfinite(self.appear_time) or self.appear_time < 0:
            raise ValueError("Некорректное время появления пассажира")

    @property
    def direction(self):
        """
        Показывает, куда хочет ехать пассажир.

        :returns: UP, если пассажир едет вверх, иначе DOWN
        :rtype: Direction
        """
        if self.end_floor > self.start_floor:
            return Direction.UP
        return Direction.DOWN


@dataclass
class Elevator:
    """
    Лифт.

    :param id: Номер лифта
    :type id: int
    :param speed: Скорость в этажах в секунду
    :type speed: int or float
    :param type: Тип лифта
    :type type: ElevatorType
    :param capacity: Вместимость, максимум пассажиров
    :type capacity: int
    :param position: Текущее положение, может быть между этажами
    :type position: int or float
    :param algorithm: Название алгоритма лифта
    :type algorithm: str
    :param status: Состояние лифта
    :type status: ElevatorStatus
    :param direction: Направление движения прямо сейчас
    :type direction: Direction
    :param next_direction: Направление, в котором лифт поедет после остановки
    :type next_direction: Direction
    :param passengers: Список пассажиров внутри лифта
    :type passengers: list[Passenger]
    :param assigned_requests: Список пассажиров, назначенных этому лифту
        и ожидающих посадки
    :type assigned_requests: list[Passenger]
    :raises ValueError: Если номер лифта меньше единицы, скорость
        неположительная или не является конечным числом, вместимость
        не является положительным целым числом, положение лифта
        меньше единицы или не является конечным числом, указан
        неизвестный тип лифта или превышена вместимость.
    """

    id: int
    speed: float
    type: ElevatorType
    capacity: int
    position: float
    algorithm: str
    status: ElevatorStatus = ElevatorStatus.STOP
    direction: Direction = Direction.STAND
    next_direction: Direction = Direction.STAND
    passengers: list = field(default_factory=list)
    assigned_requests: list[Passenger] = field(default_factory=list)

    def __post_init__(self):
        """Проверяет корректность параметров лифта.

        Raises:
            ValueError: Если параметры лифта некорректны.
        """
        if self.id < 1:
            raise ValueError("Номер лифта должен быть положительным")

        if not math.isfinite(self.speed) or self.speed <= 0:
            raise ValueError("Некорректная скорость лифта")

        if type(self.capacity) is not int or self.capacity <= 0:
            raise ValueError("Вместимость должна быть целым положительным числом")

        if not math.isfinite(self.position) or self.position < 1:
            raise ValueError("Некорректное положение лифта")

        if not isinstance(self.type, ElevatorType):
            raise ValueError("Неизвестный тип лифта")

        if len(self.passengers) > self.capacity:
            raise ValueError("Превышена вместимость лифта")

    def has_space(self):
        """
        Проверяет, есть ли в лифте свободное место.

        :returns: True, если пассажиров меньше вместимости
        :rtype: bool
        """
        return self.capacity > len(self.passengers)

    def board(self, passenger):
        """
        Сажает пассажира в лифт.

        :param passenger: Пассажир, который хочет сесть
        :type passenger: Passenger
        :returns: True, если пассажир сел, иначе False
        :rtype: bool
        """
        if self.status != ElevatorStatus.STOP:
            return False
        if self.position != passenger.start_floor:
            return False
        if passenger.status != PassengerStatus.WAITING:
            return False
        if passenger.assigned_elevator_id != self.id:
            return False
        if not self.has_space():
            return False
        if self.next_direction == Direction.STAND:
            self.next_direction = passenger.direction
        elif self.next_direction != passenger.direction:
            return False
        self.passengers.append(passenger)
        passenger.status = PassengerStatus.GOING
        return True

    def go_out(self, floor):
        """
        Высаживает пассажиров, которым нужен этот этаж.

        :param floor: Этаж остановки
        :type floor: int
        :returns: Пассажиры, которые вышли
        :rtype: list
        """
        if self.position != floor:
            return []
        if self.status != ElevatorStatus.STOP:
            return []
        not_leave = []
        leave = []
        for i in self.passengers:
            if i.end_floor == floor:
                i.status = PassengerStatus.ARRIVED
                leave.append(i)
            else:
                not_leave.append(i)
        self.passengers = not_leave
        if not self.passengers:
            self.next_direction = Direction.STAND
        return leave
