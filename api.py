import sqlite3

from fastapi import FastAPI

app = FastAPI(title="Traffic API")


def query(sql):
    with sqlite3.connect("traffic.db") as db:
        return db.execute(sql).fetchall()


@app.get("/stats/total")
def total():
    rows = query("SELECT vehicle, COUNT(*) FROM counts GROUP BY vehicle")
    return {vehicle: count for vehicle, count in rows}


@app.get("/stats/timeline")
def timeline():
    rows = query("""
        SELECT strftime('%H:%M', ts, 'unixepoch', 'localtime') AS minute, vehicle, COUNT(*)
        FROM counts GROUP BY minute, vehicle ORDER BY minute
    """)
    return [{"minute": m, "vehicle": v, "count": c} for m, v, c in rows]