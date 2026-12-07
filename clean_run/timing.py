"""Timing helper: 5 runs, discard the first, report the median of the other 4 (ms)."""
import re
import sqlite3
import statistics
import sys
import time


def load_queries(path):
    text = open(path, encoding="utf-8").read()
    parts = re.split(r"^-- (Q\d\w*)\s*$", text, flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def median_ms(con, sql, runs=5):
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        con.execute(sql).fetchall()
        times.append((time.perf_counter() - t0) * 1000)
    return statistics.median(times[1:]), times


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "queries_final.sql"
    con = sqlite3.connect("shop.db")
    for name, sql in load_queries(path).items():
        med, _ = median_ms(con, sql)
        print("%s  median %9.1f ms" % (name, med))
