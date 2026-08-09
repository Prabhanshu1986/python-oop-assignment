"""Complete solutions for the Python OOPs assignment.

Run all non-interactive demonstrations:

    python oops_assignment_solutions.py

Run the interactive higher/lower card game:

    python oops_assignment_solutions.py --card-game

Run the built-in correctness checks:

    python oops_assignment_solutions.py --self-test
"""

from __future__ import annotations

import argparse
import math
import random
from abc import ABC, abstractmethod
from collections import defaultdict
from datetime import date, datetime
from typing import Callable, Iterable, Mapping, Sequence


# ---------------------------------------------------------------------------
# Q1. Multiple inheritance
# ---------------------------------------------------------------------------


class Employee:
    """Store the employee details requested by the assignment."""

    def __init__(
        self,
        employee_id: str = "",
        gender: str = "",
        salary: float = 0.0,
        performance_rating: int = 0,
    ) -> None:
        self.employee_id = employee_id
        self.gender = gender
        self.salary = float(salary)
        self.performance_rating = performance_rating
        self._validate_rating()

    def _validate_rating(self) -> None:
        if not 0 <= self.performance_rating <= 5:
            raise ValueError("Performance rating must be between 0 and 5.")

    def get(self) -> "Employee":
        """Read employee details from the keyboard."""

        self.employee_id = input("Employee ID: ").strip()
        self.gender = input("Gender: ").strip()
        self.salary = float(input("Salary: "))
        self.performance_rating = int(input("Performance rating (0-5): "))
        self._validate_rating()
        return self


class JoiningDetail:
    """Store an employee's date of joining."""

    DATE_FORMAT = "%Y-%m-%d"

    def __init__(self, date_of_joining: date | None = None) -> None:
        self.date_of_joining = date_of_joining or date.today()

    def getDoJ(self) -> "JoiningDetail":
        """Read a joining date in YYYY-MM-DD format."""

        raw_date = input("Date of joining (YYYY-MM-DD): ").strip()
        self.date_of_joining = datetime.strptime(
            raw_date, self.DATE_FORMAT
        ).date()
        return self


class Information(Employee, JoiningDetail):
    """Combine Employee and JoiningDetail through multiple inheritance."""

    def __init__(
        self,
        employee_id: str = "",
        gender: str = "",
        salary: float = 0.0,
        performance_rating: int = 0,
        date_of_joining: date | None = None,
    ) -> None:
        Employee.__init__(
            self,
            employee_id,
            gender,
            salary,
            performance_rating,
        )
        JoiningDetail.__init__(self, date_of_joining)

    @classmethod
    def readData(cls, employee_count: int | None = None) -> list["Information"]:
        """Read multiple employees from the keyboard."""

        if employee_count is None:
            employee_count = int(input("Number of employees: "))
        if employee_count < 0:
            raise ValueError("Employee count cannot be negative.")

        employees: list[Information] = []
        for employee_number in range(1, employee_count + 1):
            print(f"\nEmployee {employee_number}")
            employee = cls()
            employee.get()
            employee.getDoJ()
            employees.append(employee)
        return employees

    @staticmethod
    def top_three(employees: Iterable["Information"]) -> list["Information"]:
        """Return the three highest-rated employees in joining-date order."""

        ranked = sorted(
            employees,
            key=lambda employee: (
                -employee.performance_rating,
                employee.date_of_joining,
                employee.employee_id,
            ),
        )
        return sorted(
            ranked[:3],
            key=lambda employee: (
                employee.date_of_joining,
                employee.employee_id,
            ),
        )

    @staticmethod
    def display(employees: Iterable["Information"]) -> None:
        """Display employee details in a compact table."""

        print(
            f"{'ID':<8} {'Gender':<10} {'Salary':>10} "
            f"{'Rating':>8} {'Joining date':>14}"
        )
        print("-" * 56)
        for employee in employees:
            print(
                f"{employee.employee_id:<8} "
                f"{employee.gender:<10} "
                f"{employee.salary:>10.2f} "
                f"{employee.performance_rating:>8} "
                f"{employee.date_of_joining:%Y-%m-%d}"
            )


# ---------------------------------------------------------------------------
# Q2. Polymorphism with vehicle fares
# ---------------------------------------------------------------------------


class Vehicle:
    """Base class providing the fare interface used by every vehicle."""

    vehicle_type = "Vehicle"

    def Fare(self, fare: float) -> float:
        """Return a validated fare value."""

        fare = float(fare)
        if fare < 0:
            raise ValueError("Fare cannot be negative.")
        return fare


class Bus(Vehicle):
    vehicle_type = "Bus"


class Car(Vehicle):
    vehicle_type = "Car"


class Train(Vehicle):
    vehicle_type = "Train"


class Truck(Vehicle):
    vehicle_type = "Truck"


class Ship(Vehicle):
    vehicle_type = "Ship"


def total_vehicle_fare(vehicle_fares: Iterable[tuple[Vehicle, float]]) -> float:
    """Call the same Fare method polymorphically for different vehicles."""

    return sum(vehicle.Fare(fare) for vehicle, fare in vehicle_fares)


# ---------------------------------------------------------------------------
# Q3. Highest cricket score
# ---------------------------------------------------------------------------


def Max_Score(
    matches: Mapping[str, Mapping[str, int]],
) -> tuple[str, int]:
    """Return the player and highest individual score across all matches.

    This follows the PDF's example, where a score of 200 produces
    ``("Balaji", 200)`` rather than the sum of that player's match scores.
    """

    top_player = ""
    top_score: int | None = None

    for match in matches.values():
        for player, score in match.items():
            if top_score is None or score > top_score:
                top_player = player
                top_score = int(score)

    if top_score is None:
        raise ValueError("At least one player score is required.")
    return top_player, top_score


def max_total_score(
    matches: Mapping[str, Mapping[str, int]],
) -> tuple[str, int]:
    """Return the top player after adding scores from every match.

    The PDF uses the words "highest total score" as well as an example that
    returns the highest single-match score. This helper covers the total-score
    interpretation while Max_Score follows the example exactly.
    """

    totals: defaultdict[str, int] = defaultdict(int)
    for match in matches.values():
        for player, score in match.items():
            totals[player] += int(score)

    if not totals:
        raise ValueError("At least one player score is required.")
    return max(totals.items(), key=lambda item: item[1])


# ---------------------------------------------------------------------------
# Q4. Higher/lower card game
# ---------------------------------------------------------------------------


class HigherLowerCardGame:
    """Eight-card higher/lower game with the assignment's scoring rules."""

    SUITS = ("Clubs", "Diamonds", "Hearts", "Spades")
    RANK_NAMES = {
        11: "Jack",
        12: "Queen",
        13: "King",
        14: "Ace",
    }

    def __init__(
        self,
        seed: int | None = None,
        cards: Sequence[tuple[int, str]] | None = None,
    ) -> None:
        if cards is None:
            deck = [
                (rank, suit)
                for suit in self.SUITS
                for rank in range(2, 15)
            ]
            cards = random.Random(seed).sample(deck, 8)
        if len(cards) != 8:
            raise ValueError("Exactly 8 cards are required.")
        self.cards = list(cards)
        self.score = 0

    @classmethod
    def card_name(cls, card: tuple[int, str]) -> str:
        rank, suit = card
        return f"{cls.RANK_NAMES.get(rank, str(rank))} of {suit}"

    @staticmethod
    def is_correct(current_rank: int, next_rank: int, guess: str) -> bool:
        """Return whether a higher/lower prediction is correct."""

        normalized_guess = guess.strip().lower()
        if normalized_guess not in {"higher", "lower"}:
            raise ValueError("Guess must be 'higher' or 'lower'.")
        if next_rank == current_rank:
            return False
        if normalized_guess == "higher":
            return next_rank > current_rank
        return next_rank < current_rank

    def apply_guess(
        self,
        current_card: tuple[int, str],
        next_card: tuple[int, str],
        guess: str,
    ) -> bool:
        correct = self.is_correct(current_card[0], next_card[0], guess)
        self.score += 20 if correct else -15
        return correct

    def simulate(
        self,
        guesses: Sequence[str],
    ) -> list[tuple[str, str, str, bool, int]]:
        """Run a deterministic game without user input."""

        if len(guesses) != 7:
            raise ValueError("Seven guesses are required for eight cards.")

        rounds = []
        for current_card, next_card, guess in zip(
            self.cards,
            self.cards[1:],
            guesses,
        ):
            correct = self.apply_guess(current_card, next_card, guess)
            rounds.append(
                (
                    self.card_name(current_card),
                    guess,
                    self.card_name(next_card),
                    correct,
                    self.score,
                )
            )
        return rounds

    def play(
        self,
        input_function: Callable[[str], str] = input,
        output_function: Callable[[str], None] = print,
    ) -> int:
        """Play the game interactively and return the final score."""

        self.score = 0
        output_function(f"First card: {self.card_name(self.cards[0])}")

        for current_card, next_card in zip(self.cards, self.cards[1:]):
            while True:
                guess = input_function("Will the next card be higher or lower? ")
                if guess.strip().lower() in {"higher", "lower"}:
                    break
                output_function("Please enter 'higher' or 'lower'.")

            correct = self.apply_guess(current_card, next_card, guess)
            output_function(f"Next card: {self.card_name(next_card)}")
            output_function(
                f"{'Correct' if correct else 'Incorrect'}! "
                f"Current score: {self.score}"
            )

        output_function(f"Final score: {self.score}")
        return self.score


# ---------------------------------------------------------------------------
# Q5. Dictionary update
# ---------------------------------------------------------------------------


def move_car(car: dict[str, object]) -> dict[str, object]:
    """Update x_position according to the car's speed."""

    increments = {"slow": 2, "medium": 9, "fast": 22}
    speed = str(car.get("speed", "")).lower()
    if speed not in increments:
        raise ValueError("Speed must be slow, medium, or fast.")

    car["x_position"] = int(car.get("x_position", 0)) + increments[speed]
    return car


# ---------------------------------------------------------------------------
# Q6. Abstraction
# ---------------------------------------------------------------------------


class Shape(ABC):
    """Abstract base class: subclasses must implement area()."""

    @abstractmethod
    def area(self) -> float:
        """Return the area of the shape."""


class Circle(Shape):
    def __init__(self, radius: float) -> None:
        if radius < 0:
            raise ValueError("Radius cannot be negative.")
        self.radius = radius

    def area(self) -> float:
        return math.pi * self.radius**2


class Rectangle(Shape):
    def __init__(self, width: float, height: float) -> None:
        if width < 0 or height < 0:
            raise ValueError("Dimensions cannot be negative.")
        self.width = width
        self.height = height

    def area(self) -> float:
        return self.width * self.height


# ---------------------------------------------------------------------------
# Q7. Polymorphism with protected and private members
# ---------------------------------------------------------------------------


class Notification:
    """Base notification using protected and name-mangled members."""

    def __init__(self, recipient: str, message: str) -> None:
        self._recipient = recipient  # Protected by naming convention.
        self.__message = message  # Becomes _Notification__message.

    def _get_message(self) -> str:
        return self.__message

    def send(self) -> str:
        raise NotImplementedError


class EmailNotification(Notification):
    def send(self) -> str:
        return f"Email to {self._recipient}: {self._get_message()}"


class SMSNotification(Notification):
    def send(self) -> str:
        return f"SMS to {self._recipient}: {self._get_message()}"


def send_notifications(notifications: Iterable[Notification]) -> list[str]:
    """Demonstrate polymorphism by invoking send() on different classes."""

    return [notification.send() for notification in notifications]


# ---------------------------------------------------------------------------
# Q8. map() and filter()
# ---------------------------------------------------------------------------


def square_natural_numbers(numbers: Iterable[int]) -> list[int]:
    """Filter natural numbers and return their squares using map()."""

    natural_numbers = filter(
        lambda number: (
            isinstance(number, int)
            and not isinstance(number, bool)
            and number > 0
        ),
        numbers,
    )
    return list(map(lambda number: number**2, natural_numbers))


# ---------------------------------------------------------------------------
# Q9-Q12. Triangle hierarchy
# ---------------------------------------------------------------------------


class Triangle:
    number_of_sides = 3

    def __init__(
        self,
        angle1: float,
        angle2: float,
        angle3: float,
    ) -> None:
        self.angle1 = float(angle1)
        self.angle2 = float(angle2)
        self.angle3 = float(angle3)

    @property
    def angles(self) -> tuple[float, float, float]:
        return self.angle1, self.angle2, self.angle3

    def check_angles(self) -> bool:
        """Return True only when the three angles form a triangle."""

        valid = (
            all(angle > 0 for angle in self.angles)
            and math.isclose(sum(self.angles), 180.0, abs_tol=1e-9)
        )
        print(
            "The angles belong to a triangle."
            if valid
            else "The angles do not belong to a triangle."
        )
        return valid

    def is_acute(self) -> bool:
        return self.check_angles_silently() and all(
            angle < 90 for angle in self.angles
        )

    def is_obtuse(self) -> bool:
        return self.check_angles_silently() and any(
            angle > 90 for angle in self.angles
        )

    def check_angles_silently(self) -> bool:
        return (
            all(angle > 0 for angle in self.angles)
            and math.isclose(sum(self.angles), 180.0, abs_tol=1e-9)
        )


class IsoscelesTriangle(Triangle):
    def is_isosceles(self) -> bool:
        a, b, c = self.angles
        return self.check_angles_silently() and (
            math.isclose(a, b)
            or math.isclose(b, c)
            or math.isclose(a, c)
        )


class RightTriangle(Triangle):
    def is_right(self) -> bool:
        return self.check_angles_silently() and any(
            math.isclose(angle, 90.0) for angle in self.angles
        )


class EquilateralTriangle(Triangle):
    def is_equilateral(self) -> bool:
        a, b, c = self.angles
        return (
            self.check_angles_silently()
            and math.isclose(a, b)
            and math.isclose(b, c)
        )


class IsoscelesRightTriangle(IsoscelesTriangle, RightTriangle):
    """Q12: multiple inheritance from the two triangle subclasses."""

    def is_isosceles_right(self) -> bool:
        return self.is_isosceles() and self.is_right()


# Compatibility aliases matching the exact class names used in the PDF.
isosceles_triangle = IsoscelesTriangle
right_triangle = RightTriangle
equilateral_triangle = EquilateralTriangle
isosceles_right_triangle = IsoscelesRightTriangle


# ---------------------------------------------------------------------------
# Demonstrations and self-checks
# ---------------------------------------------------------------------------


def heading(question: str) -> None:
    print(f"\n{'=' * 12} {question} {'=' * 12}")


def demonstrate_q1() -> None:
    heading("Q1 - Multiple inheritance")
    employees = [
        Information("E101", "Female", 72_000, 5, date(2021, 6, 15)),
        Information("E102", "Male", 68_000, 4, date(2020, 1, 10)),
        Information("E103", "Male", 81_000, 5, date(2019, 11, 20)),
        Information("E104", "Female", 60_000, 3, date(2018, 7, 1)),
        Information("E105", "Non-binary", 79_000, 5, date(2022, 3, 5)),
    ]
    print("Top three by rating, displayed by ascending joining date:")
    Information.display(Information.top_three(employees))


def demonstrate_q2() -> None:
    heading("Q2 - Vehicle fare polymorphism")
    vehicle_fares = [
        (Bus(), 50),
        (Car(), 120),
        (Train(), 75),
        (Truck(), 200),
        (Ship(), 300),
    ]
    for vehicle, fare in vehicle_fares:
        print(f"{vehicle.vehicle_type}: {vehicle.Fare(fare):.2f}")
    print(f"TotalFare: {total_vehicle_fare(vehicle_fares):.2f}")


def demonstrate_q3() -> None:
    heading("Q3 - Cricket score")
    matches = {
        "test1": {"Dhoni": 56, "Balaji": 94},
        "test2": {"Balaji": 80, "Dravid": 105},
    }
    assignment_example = {
        "test1": {"Dhoni": 56, "Balaji": 85},
        "test2": {"Dhoni": 87, "Balaji": 200},
    }
    print(f"Highest individual score: {Max_Score(matches)}")
    print(f"Assignment example: {Max_Score(assignment_example)}")
    print(f"Highest combined score: {max_total_score(matches)}")


def demonstrate_q4() -> None:
    heading("Q4 - Higher/lower card game")
    game = HigherLowerCardGame(seed=7)
    guesses = ["higher", "lower", "higher", "lower", "higher", "lower", "higher"]
    for current, guess, next_card, correct, score in game.simulate(guesses):
        result = "correct" if correct else "incorrect"
        print(
            f"{current} -> guessed {guess} -> {next_card}: "
            f"{result}; score={score}"
        )
    print("Use --card-game to play interactively.")


def demonstrate_q5() -> None:
    heading("Q5 - Car dictionary")
    car_0: dict[str, object] = {
        "color": "blue",
        "speed": "medium",
        "x_position": 10,
        "y_position": 72,
    }
    print(move_car(car_0))


def demonstrate_q6() -> None:
    heading("Q6 - Abstraction")
    shapes: list[Shape] = [Circle(3), Rectangle(4, 5)]
    for shape in shapes:
        print(f"{type(shape).__name__} area: {shape.area():.2f}")


def demonstrate_q7() -> None:
    heading("Q7 - Polymorphism and name mangling")
    email = EmailNotification("learner@example.com", "Assignment received")
    sms = SMSNotification("+91-9000000000", "Assignment received")
    for result in send_notifications([email, sms]):
        print(result)
    print(
        "Private member through its mangled name:",
        email._Notification__message,  # noqa: SLF001 - intentional demonstration
    )


def demonstrate_q8() -> None:
    heading("Q8 - map() and filter()")
    numbers = list(range(1, 51))
    print(square_natural_numbers(numbers))


def demonstrate_q9_to_q12() -> None:
    heading("Q9-Q12 - Triangle hierarchy")

    triangle = Triangle(50, 60, 70)
    print(f"Number of sides: {triangle.number_of_sides}")
    print(f"Valid: {triangle.check_angles()}")
    print(f"Acute: {triangle.is_acute()}")
    print(f"Obtuse: {triangle.is_obtuse()}")

    isosceles = IsoscelesTriangle(70, 70, 40)
    right = RightTriangle(90, 60, 30)
    equilateral = EquilateralTriangle(60, 60, 60)
    isosceles_right = IsoscelesRightTriangle(45, 45, 90)

    print(f"Isosceles property: {isosceles.is_isosceles()}")
    print(f"Right-triangle property: {right.is_right()}")
    print(f"Equilateral property: {equilateral.is_equilateral()}")
    print(
        "Isosceles-right property:",
        isosceles_right.is_isosceles_right(),
    )


def run_all_demonstrations() -> None:
    demonstrate_q1()
    demonstrate_q2()
    demonstrate_q3()
    demonstrate_q4()
    demonstrate_q5()
    demonstrate_q6()
    demonstrate_q7()
    demonstrate_q8()
    demonstrate_q9_to_q12()


def run_self_checks() -> None:
    """Perform lightweight checks for every assignment solution."""

    employees = [
        Information("1", "F", 1, 5, date(2022, 1, 1)),
        Information("2", "M", 1, 4, date(2018, 1, 1)),
        Information("3", "F", 1, 5, date(2020, 1, 1)),
        Information("4", "M", 1, 5, date(2021, 1, 1)),
    ]
    assert [employee.employee_id for employee in Information.top_three(employees)] == [
        "3",
        "4",
        "1",
    ]

    assert total_vehicle_fare(
        [(Bus(), 10), (Car(), 20), (Train(), 30), (Truck(), 40), (Ship(), 50)]
    ) == 150

    scores = {
        "test1": {"Dhoni": 56, "Balaji": 85},
        "test2": {"Dhoni": 87, "Balaji": 200},
    }
    assert Max_Score(scores) == ("Balaji", 200)
    assert max_total_score(scores) == ("Balaji", 285)

    assert HigherLowerCardGame.is_correct(3, 4, "higher")
    assert HigherLowerCardGame.is_correct(4, 3, "lower")
    assert not HigherLowerCardGame.is_correct(3, 3, "higher")

    assert move_car(
        {"x_position": 10, "y_position": 72, "speed": "medium"}
    )["x_position"] == 19

    assert math.isclose(Circle(2).area(), 4 * math.pi)
    assert Rectangle(3, 4).area() == 12

    notices: list[Notification] = [
        EmailNotification("a@example.com", "Hello"),
        SMSNotification("123", "Hello"),
    ]
    assert send_notifications(notices) == [
        "Email to a@example.com: Hello",
        "SMS to 123: Hello",
    ]

    assert square_natural_numbers(range(1, 51)) == [
        number**2 for number in range(1, 51)
    ]

    assert Triangle.number_of_sides == 3
    assert Triangle(50, 60, 70).check_angles_silently()
    assert Triangle(50, 60, 70).is_acute()
    assert Triangle(100, 40, 40).is_obtuse()
    assert IsoscelesTriangle(70, 70, 40).is_isosceles()
    assert RightTriangle(90, 60, 30).is_right()
    assert EquilateralTriangle(60, 60, 60).is_equilateral()
    assert IsoscelesRightTriangle(45, 45, 90).is_isosceles_right()

    print("All self-checks passed.")


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Solutions for the Python OOPs assignment."
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--card-game",
        action="store_true",
        help="play Question 4 interactively",
    )
    mode.add_argument(
        "--self-test",
        action="store_true",
        help="run correctness checks instead of demonstrations",
    )
    return parser.parse_args()


def main() -> None:
    arguments = parse_arguments()
    if arguments.card_game:
        HigherLowerCardGame().play()
    elif arguments.self_test:
        run_self_checks()
    else:
        run_all_demonstrations()


if __name__ == "__main__":
    main()
