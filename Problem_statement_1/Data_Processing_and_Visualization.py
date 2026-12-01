import os
import threading
import time

import matplotlib.pyplot as plt
import pandas as pd
import requests
from flask import Flask, jsonify
from werkzeug.serving import make_server

HOST = "127.0.0.1"
PORT = 5000
API_URL = f"http://{HOST}:{PORT}/api/students"

students = [
    {"id": 1, "name": "Amit", "score": 85},
    {"id": 2, "name": "Priya", "score": 92},
    {"id": 3, "name": "Rahul", "score": 76},
    {"id": 4, "name": "Sneha", "score": 88},
    {"id": 5, "name": "Rohan", "score": 67},
    {"id": 6, "name": "Neha", "score": 95},
    {"id": 7, "name": "Akash", "score": 72},
    {"id": 8, "name": "Pooja", "score": 81},
    {"id": 9, "name": "Karan", "score": 79},
    {"id": 10, "name": "Anjali", "score": 90}
]

app = Flask(__name__)


@app.route("/api/students", methods=["GET"])
def get_students():
    return jsonify(students)


def start_server():
    server = make_server(HOST, PORT, app)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def wait_for_server(retries=20, delay=0.25):
    for _ in range(retries):
        try:
            requests.get(API_URL, timeout=1)
            return
        except requests.exceptions.ConnectionError:
            time.sleep(delay)
    raise RuntimeError("API server did not start.")


def fetch_students():
    response = requests.get(API_URL, timeout=10)
    response.raise_for_status()
    return response.json()


def process_data(data):
    df = pd.DataFrame(data)

    if df.empty:
        raise ValueError("No student records found.")

    if not {"name", "score"}.issubset(df.columns):
        raise ValueError("Required fields are missing.")

    df["score"] = pd.to_numeric(df["score"], errors="coerce")
    df = df.dropna(subset=["name", "score"])
    df = df[df["score"].between(0, 100)]

    if df.empty:
        raise ValueError("No valid student scores found.")

    return df


def calculate_statistics(df):
    average = df["score"].mean()

    print("\nSTUDENT SCORE ANALYSIS")
    print("-" * 40)
    print(df[["name", "score"]].to_string(index=False))
    print("-" * 40)
    print(f"Total Students : {len(df)}")
    print(f"Average Score  : {average:.2f}")
    print(f"Highest Score  : {df['score'].max()}")
    print(f"Lowest Score   : {df['score'].min()}")

    return average


def create_chart(df, average):
    plt.figure(figsize=(12, 6))

    colors = [
        "seagreen" if score >= average else "tomato"
        for score in df["score"]
    ]

    bars = plt.bar(df["name"], df["score"], color=colors, edgecolor="black")

    plt.axhline(
        y=average,
        color="blue",
        linestyle="--",
        linewidth=2,
        label=f"Average Score: {average:.2f}"
    )

    plt.bar_label(bars, fmt="%.0f", padding=3)
    plt.title("Student Test Score Analysis")
    plt.xlabel("Student Name")
    plt.ylabel("Test Score")
    plt.ylim(0, 110)
    plt.xticks(rotation=30)
    plt.legend()
    plt.tight_layout()

    os.makedirs("outputs", exist_ok=True)
    plt.savefig("outputs/student_scores.png", dpi=300)
    print("\nChart saved to outputs/student_scores.png")

    plt.show()
    plt.close()


def main():
    server = start_server()

    try:
        wait_for_server()
        data = fetch_students()
        print("Student data fetched successfully.")

        df = process_data(data)
        average = calculate_statistics(df)
        create_chart(df, average)

    except requests.exceptions.RequestException as error:
        print(f"API Error: {error}")

    except (ValueError, RuntimeError) as error:
        print(f"Error: {error}")

    finally:
        server.shutdown()


if __name__ == "__main__":
    main()