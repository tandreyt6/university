def add(a: int, b: int) -> int:
    return a + b


def is_even(number: int) -> bool:
    return number % 2 == 0


def divide(a: float, b: float) -> float:
    if b == 0:
        raise ValueError("Деление на ноль невозможно")
    return a / b


class BankAccount:
    def __init__(self, balance: float = 0):
        if balance < 0:
            raise ValueError("Начальный баланс не может быть отрицательным")
        self.balance = balance

    def deposit(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Сумма пополнения должна быть положительной")
        self.balance += amount
        return self.balance

    def withdraw(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Сумма снятия должна быть положительной")
        if amount > self.balance:
            raise ValueError("Недостаточно средств")
        self.balance -= amount
        return self.balance
