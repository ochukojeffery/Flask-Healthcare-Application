"""Insert random sample users so you can test the notebook before real data exists."""
import random
from db import get_collection
from user import User, EXPENSE_CATEGORIES

random.seed(42)
col = get_collection()
n = 0
for _ in range(80):
    age = random.randint(18, 65)
    gender = random.choice(["Male", "Female", "Other"])
    income = round(random.gauss(150000 + (age - 18) * 4000, 40000), 2)
    income = max(income, 30000)
    exp = {c: round(income * random.uniform(0.02, 0.2), 2) for c in EXPENSE_CATEGORIES if random.random() > 0.3}
    col.insert_one(User(age, gender, income, exp).to_document())
    n += 1
print(f"Inserted {n} sample users")
