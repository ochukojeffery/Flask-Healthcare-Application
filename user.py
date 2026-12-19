"""User class: validates, processes and converts one respondent's data."""

EXPENSE_CATEGORIES = ["utilities", "entertainment", "school_fees", "shopping", "healthcare"]
CSV_COLUMNS = ["age", "gender", "total_income"] + EXPENSE_CATEGORIES + ["total_expenses", "savings"]


class User:
    def __init__(self, age, gender, total_income, expenses=None):
        self.age = int(age)
        self.gender = str(gender).strip().title()
        self.total_income = float(total_income)
        # Only keep known categories; missing ones default to 0
        expenses = expenses or {}
        self.expenses = {c: float(expenses.get(c, 0) or 0) for c in EXPENSE_CATEGORIES}
        self.validate()

    def validate(self):
        if not 0 < self.age < 120:
            raise ValueError("Age must be between 1 and 119.")
        if self.gender not in ("Male", "Female", "Other"):
            raise ValueError("Gender must be Male, Female or Other.")
        if self.total_income < 0:
            raise ValueError("Total income cannot be negative.")
        if any(v < 0 for v in self.expenses.values()):
            raise ValueError("Expenses cannot be negative.")

    @property
    def total_expenses(self):
        return sum(self.expenses.values())

    @property
    def savings(self):
        return self.total_income - self.total_expenses

    def to_document(self):
        """Shape stored in MongoDB."""
        return {
            "age": self.age,
            "gender": self.gender,
            "total_income": self.total_income,
            "expenses": self.expenses,
        }

    @classmethod
    def from_document(cls, doc):
        return cls(doc["age"], doc["gender"], doc["total_income"], doc.get("expenses", {}))

    def to_csv_row(self):
        row = {"age": self.age, "gender": self.gender, "total_income": self.total_income}
        row.update(self.expenses)
        row["total_expenses"] = self.total_expenses
        row["savings"] = self.savings
        return row

    def __repr__(self):
        return f"User(age={self.age}, gender={self.gender}, income={self.total_income})"
