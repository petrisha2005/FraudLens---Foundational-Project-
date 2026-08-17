import os
import random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

MERCHANT_CATEGORIES = [
    "Grocery",
    "Food",
    "Shopping",
    "Travel",
    "Utilities",
    "Entertainment",
    "Healthcare",
    "Education"
]

TRANSACTION_TYPES = [
    "UPI_PAYMENT",
    "UPI_TRANSFER",
    "BILL_PAYMENT"
]
def generate_users(num_users):
    users = []

    for i in range(num_users):

        user = {
            "user_id": f"USER_{i+1}",

            # Average spending behavior
            "avg_amount": round(
                np.random.lognormal(mean=6, sigma=1),
                2
            ),

            # Home location
            "home_lat": np.random.uniform(
                8.0, 20.0
            ),

            "home_lon": np.random.uniform(
                72.0, 85.0
            ),

            # Known devices
            "devices": [
                f"DEVICE_{random.randint(1000,9999)}",
                f"DEVICE_{random.randint(1000,9999)}"
            ]
        }

        users.append(user)

    return users

def generate_legitimate_transactions(users, num_transactions):
    transactions = []

    start_date = datetime(2026, 1, 1)

    for i in range(num_transactions):

        user = random.choice(users)

        # Generate amount around user's normal spending
        amount = np.random.normal(
            loc=user["avg_amount"],
            scale=user["avg_amount"] * 0.25
        )

        # Prevent negative transactions
        amount = max(10, amount)

        # Generate a random timestamp
        random_days = random.randint(0, 179)
        random_seconds = random.randint(0, 86399)

        timestamp = (
            start_date
            + timedelta(days=random_days, seconds=random_seconds)
        )

        # Keep most legitimate transactions in normal hours
        if timestamp.hour < 7 or timestamp.hour > 22:
            timestamp = timestamp.replace(
                hour=random.randint(8, 21),
                minute=random.randint(0, 59),
                second=random.randint(0, 59)
            )

        # Use one of the user's known devices
        device_id = random.choice(user["devices"])

        # Generate location close to user's home
        latitude = user["home_lat"] + np.random.normal(0, 0.05)
        longitude = user["home_lon"] + np.random.normal(0, 0.05)

        transaction = {
            "transaction_id": f"TXN_{i + 1:06d}",
            "user_id": user["user_id"],
            "amount": round(amount, 2),
            "timestamp": timestamp,
            "device_id": device_id,
            "latitude": latitude,
            "longitude": longitude,
            "merchant_category": random.choice(MERCHANT_CATEGORIES),
            "transaction_type": random.choice(TRANSACTION_TYPES),
            "is_fraud": 0,
            "fraud_type": "NONE"
        }

        transactions.append(transaction)

    return transactions
def inject_velocity_fraud(users, num_transactions):
    fraud_transactions = []

    transaction_id = 48001

    while len(fraud_transactions) < num_transactions:

        user = random.choice(users)

        burst_size = random.randint(5, 10)

        base_time = datetime(2026, 1, 1) + timedelta(
            days=random.randint(0, 179),
            hours=random.randint(8, 20),
            minutes=random.randint(0, 50)
        )

        for j in range(burst_size):

            if len(fraud_transactions) >= num_transactions:
                break

            timestamp = base_time + timedelta(
                minutes=random.randint(0, 9)
            )

            amount = max(
                10,
                np.random.normal(
                    user["avg_amount"],
                    user["avg_amount"] * 0.20
                )
            )

            device_id = random.choice(user["devices"])

            latitude = user["home_lat"] + np.random.normal(0, 0.03)
            longitude = user["home_lon"] + np.random.normal(0, 0.03)

            transaction = {
                "transaction_id": f"TXN_{transaction_id:06d}",
                "user_id": user["user_id"],
                "amount": round(amount, 2),
                "timestamp": timestamp,
                "device_id": device_id,
                "latitude": latitude,
                "longitude": longitude,
                "merchant_category": random.choice(MERCHANT_CATEGORIES),
                "transaction_type": random.choice(TRANSACTION_TYPES),
                "is_fraud": 1,
                "fraud_type": "VELOCITY"
            }

            fraud_transactions.append(transaction)
            transaction_id += 1

    return fraud_transactions
def inject_amount_anomaly_fraud(users, num_transactions, start_id=48501):
    fraud_transactions = []

    for i in range(num_transactions):

        user = random.choice(users)

        # Make the amount significantly larger than
        # the user's normal spending.
        multiplier = random.uniform(8, 20)

        amount = user["avg_amount"] * multiplier

        # Generate a normal-ish daytime timestamp
        timestamp = datetime(2026, 1, 1) + timedelta(
            days=random.randint(0, 179),
            hours=random.randint(8, 21),
            minutes=random.randint(0, 59),
            seconds=random.randint(0, 59)
        )

        # Use a known device and nearby location.
        # The anomaly here should primarily be the amount.
        device_id = random.choice(user["devices"])

        latitude = user["home_lat"] + np.random.normal(0, 0.05)
        longitude = user["home_lon"] + np.random.normal(0, 0.05)

        transaction = {
            "transaction_id": f"TXN_{start_id + i:06d}",
            "user_id": user["user_id"],
            "amount": round(amount, 2),
            "timestamp": timestamp,
            "device_id": device_id,
            "latitude": latitude,
            "longitude": longitude,
            "merchant_category": random.choice(MERCHANT_CATEGORIES),
            "transaction_type": random.choice(TRANSACTION_TYPES),
            "is_fraud": 1,
            "fraud_type": "AMOUNT_ANOMALY"
        }

        fraud_transactions.append(transaction)

    return fraud_transactions
def inject_odd_hour_fraud(users, num_transactions, start_id=49001):
    fraud_transactions = []

    for i in range(num_transactions):

        user = random.choice(users)

        # Generate a transaction specifically during
        # the suspicious 2 AM - 5 AM window.
        hour = random.randint(2, 5)

        timestamp = datetime(2026, 1, 1) + timedelta(
            days=random.randint(0, 179),
            hours=hour,
            minutes=random.randint(0, 59),
            seconds=random.randint(0, 59)
        )

        # Keep amount reasonably close to the user's
        # normal spending so that time is the primary anomaly.
        amount = max(
            10,
            np.random.normal(
                user["avg_amount"],
                user["avg_amount"] * 0.25
            )
        )

        # Use a known device and nearby location.
        device_id = random.choice(user["devices"])

        latitude = user["home_lat"] + np.random.normal(0, 0.05)
        longitude = user["home_lon"] + np.random.normal(0, 0.05)

        transaction = {
            "transaction_id": f"TXN_{start_id + i:06d}",
            "user_id": user["user_id"],
            "amount": round(amount, 2),
            "timestamp": timestamp,
            "device_id": device_id,
            "latitude": latitude,
            "longitude": longitude,
            "merchant_category": random.choice(MERCHANT_CATEGORIES),
            "transaction_type": random.choice(TRANSACTION_TYPES),
            "is_fraud": 1,
            "fraud_type": "ODD_HOUR"
        }

        fraud_transactions.append(transaction)

    return fraud_transactions
if __name__ == "__main__":

    users = generate_users(2000)

    legitimate_transactions = generate_legitimate_transactions(
        users,
        48000
    )

    velocity_fraud = inject_velocity_fraud(
        users,
        500
    )

    amount_fraud = inject_amount_anomaly_fraud(
        users,
        500
    )

    odd_hour_fraud = inject_odd_hour_fraud(
        users,
        500
    )

    print(f"Legitimate transactions: {len(legitimate_transactions)}")
    print(f"Velocity fraud: {len(velocity_fraud)}")
    print(f"Amount anomaly fraud: {len(amount_fraud)}")
    print(f"Odd-hour fraud: {len(odd_hour_fraud)}")

    print("\nSample odd-hour fraud:")

    for transaction in odd_hour_fraud[:3]:
        print(transaction)