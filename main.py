from client import read_settings
from output import print_results, print_state
from simulation import run_simulation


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
            interval=interval,
            on_tick=print_state,
        )

        print_results(passengers, total_time)
    except (EOFError, KeyboardInterrupt):
        print("\nПрограмма остановлена пользователем.")
    except (ValueError, RuntimeError) as error:
        print(f"\nОшибка моделирования: {error}")
    except Exception as error:
        print(f"\nНепредвиденная ошибка: {error}")


if __name__ == "__main__":
    main()