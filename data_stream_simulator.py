import pandas as pd
import numpy as np
import random
import time
from datetime import datetime

# === Configuration ===
DATA_FILE = "login_data_large.csv"
COUNTRIES = ["Germany", "France", "India", "Japan", "USA"]
COUNTRY_CODES = {"Germany": 1, "France": 0, "India": 2, "Japan": 3, "USA": 4}

# how many new logins per cycle (randomized)
MIN_LOGINS, MAX_LOGINS = 5, 15

# --- Helper: generate a random hour with night bias ---
def generate_hour():
    if random.random() < 0.3:  # 30% of time → night
        return random.uniform(22, 24) if random.random() < 0.5 else random.uniform(0, 6)
    else:
        return random.uniform(6, 22)

# --- Helper: generate failed attempts (more at night) ---
def generate_failed_attempts(hour):
    if hour >= 22 or hour <= 6:
        # more likely to fail at night
        return np.random.choice([0, 1, 2, 3, 4, 5, 6], p=[0.05, 0.05, 0.15, 0.25, 0.25, 0.15, 0.1])
    else:
        return np.random.choice([0, 1, 2, 3], p=[0.4, 0.3, 0.2, 0.1])

# --- Main simulation loop ---
print("🚀 Real-time Login Simulator started.")
print("💾 Writing continuously to:", DATA_FILE)
print("Press Ctrl+C to stop.\n")

while True:
    # Random number of rows to add
    n_new = random.randint(MIN_LOGINS, MAX_LOGINS)

    # Occasionally trigger a “burst attack”
    if random.random() < 0.1:  # 10% chance
        n_new += random.randint(10, 20)
        print("⚠️  Simulating attack burst!")

    new_data = []
    for _ in range(n_new):
        country = random.choices(COUNTRIES, weights=[0.8, 0.6, 1.2, 0.5, 0.7])[0]
        hour = generate_hour()
        failed_attempts = generate_failed_attempts(hour)
        new_data.append([hour, failed_attempts, country, COUNTRY_CODES[country]])

    new_df = pd.DataFrame(new_data, columns=["hour", "failed_attempts", "country", "country_code"])

    # Append to existing file (create if missing)
    try:
        old_df = pd.read_csv(DATA_FILE)
        df = pd.concat([old_df, new_df], ignore_index=True)
    except FileNotFoundError:
        df = new_df

    df.to_csv(DATA_FILE, index=False)
    print(f"🟢 Added {n_new} new logins at {datetime.now().strftime('%H:%M:%S')}")

    # Wait 5–10 seconds randomly
    time.sleep(random.randint(5, 10))
