from dataclasses import dataclass, field
from enum import Enum


class Passenger_Status(Enum):  # (1)
    """Состояние пассажира."""
    PENDING = 'Ждет время своего появления'
    WAITING = 'Ждёт'
    GOING = 'Едет'
    ARRIVED = 'Приехал'


class Elevator_type(Enum):  # (2)
    """Тип лифта."""
    BASIC = "Обычный"
    STRONG = "Грузовой"


class Elevator_Status(Enum):  # (3)
    """Состояние лифта."""
    STOP = "На месте"
    MOVE = "В движении"


class Direction(Enum):  # (4)
    """Направление движения."""
    UP = 1
    DOWN = -1
    STAND = 0


@dataclass
class Passenger:  # Модель пассажира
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
    :type status: Passenger_Status
    :param assigned_elevator_id: Номер лифта, назначенного пассажиру
    :type assigned_elevator_id: int or None
    :raises ValueError: Если этаж отправления и этаж назначения совпадают
    """
    name: str
    start_floor: int
    end_floor: int
    appear_time: float
    status: Passenger_Status = Passenger_Status.PENDING
    assigned_elevator_id: int | None = None

    def __post_init__(self):
        """
        Проверяет параметры пассажира.

        :raises ValueError: Если этаж отправления и этаж назначения совпадают
        """
        if self.start_floor == self.end_floor:
            raise ValueError("Этаж отправления и назначения совпадают")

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
    :type type: Elevator_type
    :param capacity: Вместимость, максимум пассажиров
    :type capacity: int
    :param position: Текущее положение, может быть между этажами
    :type position: int or float
    :param algorithm: Название алгоритма лифта
    :type algorithm: str
    :param status: Состояние лифта
    :type status: Elevator_Status
    :param direction: Направление движения прямо сейчас
    :type direction: Direction
    :param next_direction: Направление, в котором лифт поедет после остановки
    :type next_direction: Direction
    :param passengers: Пассажиры внутри лифта
    :type passengers: list
    :raises ValueError: Если скорость или вместимость не больше нуля
    """
    id: int
    speed: float
    type: Elevator_type  # (2)
    capacity: int
    position: float
    algorithm: str
    status: Elevator_Status = Elevator_Status.STOP  # (3)
    direction: Direction = Direction.STAND  # (4)
    next_direction: Direction = Direction.STAND
    passengers: list = field(default_factory=list)
    assigned_requests: list[Passenger] = field(default_factory=list)

    def __post_init__(self):
        """
        Проверяет параметры лифта.

        :raises ValueError: Если скорость или вместимость не больше нуля
        """
        if self.speed <= 0 or self.capacity <= 0:
            raise ValueError("Скорость и вместимость должны превышать 0")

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
        if self.status != Elevator_Status.STOP:
            return False
        if self.position != passenger.start_floor:
            return False
        if passenger.status != Passenger_Status.WAITING:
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
        passenger.status = Passenger_Status.GOING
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
        if self.status != Elevator_Status.STOP:
            return []
        not_leave = []
        leave = []
        for i in self.passengers:
            if i.end_floor == floor:
                i.status = Passenger_Status.ARRIVED
                leave.append(i)
            else:
                not_leave.append(i)
        self.passengers = not_leave
        if not self.passengers:
            self.next_direction = Direction.STAND
        return leave