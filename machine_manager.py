import sqlite3
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_NAME = str(BASE_DIR / "digital_twin.db")

def add_machine(company_id, machine_name, machine_type, description):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO machines (
            company_id,
            machine_name,
            machine_type,
            description
        )
        VALUES (?, ?, ?, ?)
    """, (company_id, machine_name, machine_type, description))

    conn.commit()
    conn.close()


def get_company_machines(company_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT machine_id, machine_name, machine_type, description
        FROM machines
        WHERE company_id = ?
        ORDER BY machine_id DESC
    """, (company_id,))

    machines = cursor.fetchall()
    conn.close()

    return machines


def save_prediction_history(company_id, machine_id, results):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    try:
        # Confirm machine belongs to this company
        cursor.execute("""
            SELECT machine_id
            FROM machines
            WHERE machine_id = ? AND company_id = ?
        """, (machine_id, company_id))

        if cursor.fetchone() is None:
            raise ValueError("Machine does not belong to this company.")

        records = []

        for _, row in results.iterrows():

            # Identify machine type
            if "Type" in row.index:
                machine_type = str(row["Type"]).upper().strip()
            elif row.get("Type_H", 0) == 1:
                machine_type = "H"
            elif row.get("Type_L", 0) == 1:
                machine_type = "L"
            elif row.get("Type_M", 0) == 1:
                machine_type = "M"
            else:
                machine_type = "Unknown"

            # Collect machine operating parameters
            input_data = {
                "Air temperature [K]": float(row["Air temperature [K]"]),
                "Process temperature [K]": float(row["Process temperature [K]"]),
                "Rotational speed [rpm]": float(row["Rotational speed [rpm]"]),
                "Torque [Nm]": float(row["Torque [Nm]"]),
                "Tool wear [min]": float(row["Tool wear [min]"]),
                "Machine Type": machine_type
            }

            records.append((
                machine_id,
                str(row["Machine Status"]),
                float(row["Failure Probability (%)"]),
                json.dumps(input_data)
            ))

        cursor.executemany("""
            INSERT INTO predictions (
                machine_id,
                machine_status,
                failure_probability,
                input_data
            )
            VALUES (?, ?, ?, ?)
        """, records)

        conn.commit()

    finally:
        conn.close()


def get_prediction_history(machine_id, company_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT p.prediction_id,
               p.machine_status,
               p.failure_probability,
               p.prediction_date
        FROM predictions p
        INNER JOIN machines m
            ON p.machine_id = m.machine_id
        WHERE p.machine_id = ?
        AND m.company_id = ?
        ORDER BY p.prediction_id DESC
    """, (machine_id, company_id))

    history = cursor.fetchall()
    conn.close()

    return history


def get_latest_machine_readings(machine_id, company_id):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT p.input_data,
               p.machine_status,
               p.failure_probability,
               p.prediction_date
        FROM predictions p
        INNER JOIN machines m
            ON p.machine_id = m.machine_id
        WHERE p.machine_id = ?
          AND m.company_id = ?
          AND p.input_data IS NOT NULL
        ORDER BY p.prediction_id DESC
        LIMIT 1
    """, (machine_id, company_id))

    result = cursor.fetchone()
    conn.close()

    if result is None:
        return None

    return {
        "readings": json.loads(result[0]),
        "status": result[1],
        "failure_probability": result[2],
        "prediction_date": result[3]
    }


def get_company_analytics(company_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            m.machine_id,
            m.machine_name,
            COUNT(p.prediction_id),
            SUM(
                CASE WHEN p.machine_status = 'FAILURE RISK'
                THEN 1 ELSE 0 END
            ),
            AVG(p.failure_probability),
            MAX(p.prediction_date)
        FROM machines m
        LEFT JOIN predictions p
            ON m.machine_id = p.machine_id
        WHERE m.company_id = ?
        GROUP BY m.machine_id, m.machine_name
        ORDER BY m.machine_id
    """, (company_id,))

    results = cursor.fetchall()
    conn.close()

    return results
