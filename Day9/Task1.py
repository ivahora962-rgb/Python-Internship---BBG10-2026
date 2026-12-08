#1 Create a class Wallet with a private balance attribute. 
# Add deposit and withdraw methods that validate the 
# amount is positive, and a property that returns the 
# current balance without allowing it to be set directly 
# from outside the class.

class Wallet:
    def __init__(self, initial_balance=0):
        if initial_balance < 0:
            raise ValueError("Initial balance cannot be negative.")
        self.__balance = initial_balance

    @property
    def balance(self):
        """Read-only view of the current balance."""
        return self.__balance

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        self.__balance += amount

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        if amount > self.__balance:
            raise ValueError("Insufficient funds.")
        self.__balance -= amount

#2. Create a class Fraction with numerator and denominator. 
# Implement __add__ so two fractions can be added together 
# using the + operator, following the rule a/b + c/d = (a*d + c*b) / (b*d).

class Fraction:
    def __init__(self, numerator, denominator):
        if denominator == 0:
            raise ValueError("Denominator cannot be zero.")
        self.numerator = numerator
        self.denominator = denominator

    def __add__(self, other):
        if not isinstance(other, Fraction):
            return NotImplemented
        new_num = self.numerator * other.denominator + other.numerator * self.denominator
        new_den = self.denominator * other.denominator
        return Fraction(new_num, new_den)

    def __repr__(self):
        return f"Fraction({self.numerator}, {self.denominator})"

    def __str__(self):
        return f"{self.numerator}/{self.denominator}"

#3. Create a class Inventory that stores a list of items internally. 
# Implement __len__ so that calling len() on an inventory object 
# returns the number of items, and implement __getitem__ so that 
# indexing the object returns the item at that position.

class Inventory:
    def __init__(self, items=None):
        self._items = list(items) if items is not None else []

    def add(self, item):
        self._items.append(item)

    def __len__(self):
        return len(self._items)

    def __getitem__(self, index):
        return self._items[index]

    def __repr__(self):
        return f"Inventory({self._items!r})"

#4. Create a class Point with x and y. 
# Implement __eq__ so two points are equal only 
# if both coordinates match, and implement __str__ so 
# printing a point shows it in the form (x, y).

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __eq__(self, other):
        if not isinstance(other, Point):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __hash__(self):
        return hash((self.x, self.y))

    def __str__(self):
        return f"({self.x}, {self.y})"

    def __repr__(self):
        return f"Point({self.x!r}, {self.y!r})"

#5. Create a class Stack that stores items internally 
# using a private list. Implement push, pop, and __str__ so 
# that printing the stack shows all current items in a readable format.

class Stack:
    def __init__(self):
        self.__items = []

    def push(self, item):
        self.__items.append(item)

    def pop(self):
        if not self.__items:
            raise IndexError("Cannot pop from an empty stack.")
        return self.__items.pop()

    def __str__(self):
        return f"Stack({', '.join(repr(item) for item in self.__items)}) <- top"

#6. Create a class Money with an amount and a currency. 
# Implement __lt__ and __gt__ so two Money objects with 
# the same currency can be compared directly using < and >. 
# If the currencies are different, raise a ValueError instead of comparing the amounts.

class Money:
    def __init__(self, amount, currency):
        self.amount = amount
        self.currency = currency

    def _check_currency(self, other):
        if self.currency != other.currency:
            raise ValueError(
                f"Cannot compare {self.currency} with {other.currency}."
            )

    def __lt__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        self._check_currency(other)
        return self.amount < other.amount

    def __gt__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        self._check_currency(other)
        return self.amount > other.amount

    def __repr__(self):
        return f"Money({self.amount!r}, {self.currency!r})"

    def __str__(self):
        return f"{self.amount} {self.currency}"

#7. Build a context manager class called Timer using __enter__ and __exit__ that 
# prints how much time passed between entering and exiting the with block. 
# Test it by running a loop of 1 million iterations inside the with block.

import time


class Timer:
    def __enter__(self):
        self._start = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.elapsed = time.perf_counter() - self._start
        print(f"Elapsed time: {self.elapsed:.4f} seconds")
        return False  # do not suppress exceptions