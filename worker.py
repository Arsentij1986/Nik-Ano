class WORKER:
    """Класс работника Университета "Синергия".

    Атрибуты (инкапсулированы, доступ только через методы):
        _full_name (str): фамилия и инициалы работника;
        _position  (str): название занимаемой должности;
        _salary    (float): зарплата, руб. в месяц;
        _hire_year (int): год поступления на работу.
    """

    # Конструкторы 
    def __init__(self, full_name="Не указано", position="Не указано",
                 salary=0.0, hire_year=0):
        """Конструктор по умолчанию и с параметрами одновременно.

        Если аргументы не переданы, создаётся объект с полями-заглушками.
        """
        self._full_name = full_name
        self._position = position
        self._salary = salary
        self._hire_year = hire_year

    @classmethod
    def copy(cls, other):
        """Конструктор копирования: создаёт копию другого объекта WORKER."""
        return cls(other._full_name, other._position,
                   other._salary, other._hire_year)

    def __del__(self):
        """Деструктор: вызывается при уничтожении объекта сборщиком мусора."""
        # Ресурсов, требующих явного освобождения, у класса нет;
        # метод оставлен для выполнения требования задания.
        pass

    # Сеттеры (методы изменения полей)
    def set_full_name(self, full_name):
        if isinstance(full_name, str) and full_name.strip():
            self._full_name = full_name.strip()

    def set_position(self, position):
        if isinstance(position, str) and position.strip():
            self._position = position.strip()

    def set_salary(self, salary):
        if isinstance(salary, (int, float)) and salary >= 0:
            self._salary = float(salary)

    def set_hire_year(self, hire_year):
        if isinstance(hire_year, int) and 1900 <= hire_year <= 2100:
            self._hire_year = hire_year

    # Геттеры (методы получения полей) 
    def get_full_name(self):
        return self._full_name

    def get_position(self):
        return self._position

    def get_salary(self):
        return self._salary

    def get_hire_year(self):
        return self._hire_year

    # Методы согласно заданию
    def experience(self, current_year):
        """Стаж работы в годах (текущий год минус год поступления)."""
        exp = current_year - self._hire_year
        return exp if exp > 0 else 0

    def read_from_console(self):
        """Ввод данных работника с клавиатуры с проверкой корректности."""
        while True:
            value = input("  Фамилия и инициалы: ").strip()
            if value:
                self._full_name = value
                break
            print("  Ошибка! Строка не может быть пустой.")

        while True:
            value = input("  Должность: ").strip()
            if value:
                self._position = value
                break
            print("  Ошибка! Строка не может быть пустой.")

        while True:
            try:
                value = float(input("  Зарплата (руб.): "))
                if value < 0:
                    raise ValueError
                self._salary = value
                break
            except ValueError:
                print("  Ошибка! Введите неотрицательное число.")

        while True:
            try:
                value = int(input("  Год поступления на работу: "))
                if not 1900 <= value <= 2100:
                    raise ValueError
                self._hire_year = value
                break
            except ValueError:
                print("  Ошибка! Введите год в диапазоне 1900-2100.")

    def display(self):
        """Отображение полей класса на экране."""
        print(f"ФИО: {self._full_name} | Должность: {self._position} | "
              f"Зарплата: {self._salary:g} руб. | "
              f"Год поступления: {self._hire_year}")

    def has_more_experience_than(self, other, current_year):
        """Сравнение: стаж этого работника больше, чем у other."""
        return self.experience(current_year) > other.experience(current_year)
