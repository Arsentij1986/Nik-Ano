from worker import WORKER


def read_positive_int(prompt):
    """Ввод натурального числа с клавиатуры с проверкой."""
    while True:
        try:
            value = int(input(prompt))
            if value > 0:
                return value
        except ValueError:
            pass
        print("Ошибка! Введите натуральное число.")


def read_year(prompt):
    """Ввод года в диапазоне 1900-2100 с проверкой."""
    while True:
        try:
            value = int(input(prompt))
            if 1900 <= value <= 2100:
                return value
        except ValueError:
            pass
        print("Ошибка! Введите корректный год.")


def read_non_negative_int(prompt):
    """Ввод неотрицательного целого числа с проверкой."""
    while True:
        try:
            value = int(input(prompt))
            if value >= 0:
                return value
        except ValueError:
            pass
        print("Ошибка! Введите неотрицательное число.")


def main():
    workers = []  # список (List) объектов класса WORKER

    print("=== Учёт работников (класс WORKER) ===")
    count = read_positive_int("Введите количество работников: ")

    # ---- Ввод данных с клавиатуры ----
    for i in range(count):
        print(f"\nРаботник № {i + 1}:")
        w = WORKER()             # конструктор по умолчанию
        w.read_from_console()    # ввод полей с клавиатуры
        workers.append(w)

    current_year = read_year("\nВведите текущий год: ")
    min_experience = read_non_negative_int("Введите значение стажа (лет): ")

    # ---- Вывод работников со стажем больше заданного ----
    print(f"\nРаботники со стажем больше {min_experience} лет:")
    found = False
    for w in workers:
        exp = w.experience(current_year)
        if exp > min_experience:
            w.display()
            print(f" | Стаж: {exp} лет")
            found = True

    if not found:
        print("Таких работников нет.")

    print("\nПрограмма завершена.")


if __name__ == "__main__":
    main()
