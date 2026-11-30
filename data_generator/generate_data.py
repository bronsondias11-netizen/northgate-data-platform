from faker import Faker
import pandas as pd
import random
from datetime import datetime, timedelta
from pathlib import Path

fake = Faker()

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

NUM_MEMBERS = 2000
NUM_DAYS = 60

print("Generating community members...")