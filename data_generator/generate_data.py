from faker import Faker
import pandas as pd
import random
from pathlib import Path
from datetime import datetime, timedelta

fake = Faker()

# --------------------------
# Setup
# --------------------------

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

NUM_MEMBERS = 2000
NUM_VISITS = 20000

# --------------------------
# Community Members
# --------------------------

members = []

for member_id in range(1, NUM_MEMBERS + 1):
    members.append({
        "member_id": member_id,
        "first_name": fake.first_name(),
        "last_name": fake.last_name(),
        "date_of_birth": fake.date_of_birth(minimum_age=18, maximum_age=80),
        "gender": random.choice(["Male","Female","Other"]),
        "phone": fake.phone_number(),
        "emergency_contact": fake.name(),
        "created_at": fake.date_between(start_date="-5y", end_date="today")
    })

members_df = pd.DataFrame(members)
members_df.to_csv(DATA_DIR / "community_members.csv", index=False)

print("community_members.csv created")

# --------------------------
# Sites
# --------------------------

sites = [
    {
        "site_id": 1,
        "site_name": "Downtown Shelter",
        "site_type": "shelter",
        "bed_capacity": 100
    },
    {
        "site_id": 2,
        "site_name": "West Shelter",
        "site_type": "SHELTER",
        "bed_capacity": 80
    },
    {
        "site_id": 3,
        "site_name": "Community Meals",
        "site_type": "Meal_Program",
        "bed_capacity": 0
    }
]

sites_df = pd.DataFrame(sites)
sites_df.to_csv(DATA_DIR / "sites.csv", index=False)

print("sites.csv created")

# --------------------------
# Visits
# --------------------------

notes = [
    "",
    "Needs medication",
    "Phone 7805551234",
    "Diabetes treatment discussed",
    "Follow up next week",
    None
]

start_date = datetime.today() - timedelta(days=60)

visits = []

for visit_id in range(1, NUM_VISITS + 1):

    visit_date = start_date + timedelta(
        days=random.randint(0, 59)
    )

    check_in = visit_date + timedelta(
        hours=random.randint(17, 23)
    )

    check_out = check_in + timedelta(
        hours=random.randint(6, 12)
    )

    member_id = random.randint(1, NUM_MEMBERS)

    # Inject bad member IDs (about 1%)
    if random.random() < 0.01:
        member_id = 999999

    visits.append({
        "visit_id": visit_id,
        "member_id": member_id,
        "site_id": random.choice([1,2]),
        "check_in": check_in,
        "check_out": check_out,
        "bed_number": random.randint(1,100),
        "staff_notes": random.choice(notes)
    })

# Create dataframe
visits_df = pd.DataFrame(visits)

# Add duplicate records
visits_df = pd.concat(
    [visits_df, visits_df.sample(100)],
    ignore_index=True
)

visits_df.to_csv(
    DATA_DIR / "visits.csv",
    index=False
)

print("visits.csv created")
print(f"Generated {len(visits_df)} visit records")