
from database import init_db, save_event, get_connection

init_db()


def record_event(success, version, latency):
    save_event(success, version, latency)


def get_metrics(version=None, after_id=None):

    conn = get_connection()

    try:
        query = "SELECT * FROM events WHERE 1=1"
        params = []

        if version is not None:
            query += " AND version = ?"
            params.append(version)

        if after_id is not None:
            query += " AND id > ?"
            params.append(after_id)

        data = conn.execute(query, params).fetchall()

        total = len(data)
        successful = sum(e["success"] for e in data)
        failed = total - successful

        return {
            "total_requests": total,

            "successful_requests": successful,

            "failed_requests": failed,

            "success_rate": round(
                successful / total * 100, 2
            ) if total else 0,

            "error_rate": round(
                failed / total * 100, 2
            ) if total else 0,

            "average_latency": round(
                sum(e["latency"] for e in data) / total, 2
            ) if total else 0
        }

    finally:
        conn.close()


def get_latest_event_id():

    conn = get_connection()

    try:
        row = conn.execute(
            "SELECT MAX(id) FROM events"
        ).fetchone()

        return row[0] or 0

    finally:
        conn.close()
