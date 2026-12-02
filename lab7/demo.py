"""Лаба 7: транзакции, конкурентные изменения, индексы, N+1.
Запуск: python3 demo.py  (только стандартная библиотека)"""

import os
import sqlite3
import threading
import time
from pathlib import Path

DB = "lab7_demo.db"
SCHEMA = Path(__file__).parent / "schema.sql"


def fresh_db() -> sqlite3.Connection:
    if os.path.exists(DB):
        os.remove(DB)
    conn = sqlite3.connect(DB)
    conn.executescript(SCHEMA.read_text())
    conn.executemany(
        "INSERT INTO users (name, email) VALUES (?, ?)",
        [("Alina", "alina@example.com"), ("Ivan", "ivan@example.com"), ("Olga", "olga@example.com")],
    )
    conn.executemany(
        "INSERT INTO accounts (user_id, balance) VALUES (?, ?)",
        [(1, 1000), (2, 500), (3, 100)],
    )
    conn.commit()
    return conn


def balances(conn) -> list:
    return conn.execute("SELECT user_id, balance FROM accounts ORDER BY user_id").fetchall()


def transfer(conn: sqlite3.Connection, from_id: int, to_id: int, amount: int) -> None:
    """Перевод в ТРАНЗАКЦИИ: либо обе операции, либо ни одной.
    Списание атомарное: UPDATE ... WHERE balance >= amount."""
    try:
        conn.execute("BEGIN IMMEDIATE")
        cur = conn.execute(
            "UPDATE accounts SET balance = balance - ? WHERE user_id = ? AND balance >= ?",
            (amount, from_id, amount),
        )
        if cur.rowcount == 0:
            raise ValueError("Insufficient funds")
        conn.execute("UPDATE accounts SET balance = balance + ? WHERE user_id = ?", (amount, to_id))
        conn.commit()
    except Exception:
        conn.rollback()
        raise


def demo_transactions():
    print("=" * 60)
    print("1. ТРАНЗАКЦИИ")
    print("=" * 60)
    conn = fresh_db()
    print("До перевода:   ", balances(conn))

    transfer(conn, 1, 2, 100)
    print("После перевода 100 от 1 к 2:", balances(conn))

    try:
        transfer(conn, 1, 2, 100000)  # денег не хватает
    except ValueError as e:
        print(f"Перевод 100000 отклонён: {e}. ROLLBACK — балансы не изменились:")
    print("После отката:  ", balances(conn))
    conn.close()


def demo_concurrency():
    print()
    print("=" * 60)
    print("2. КОНКУРЕНТНЫЕ ИЗМЕНЕНИЯ (гонка)")
    print("=" * 60)
    fresh_db().close()
    # На счету 3 -> 100. Два потока одновременно пытаются списать по 100.
    results = []

    def worker(name):
        conn = sqlite3.connect(DB)
        try:
            transfer(conn, 3, 1, 100)
            results.append(f"{name}: SUCCESS")
        except ValueError:
            results.append(f"{name}: FAIL (Insufficient funds)")
        finally:
            conn.close()

    threads = [threading.Thread(target=worker, args=(f"Поток {i}",)) for i in (1, 2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    for r in results:
        print(r)
    conn = sqlite3.connect(DB)
    print("Итоговые балансы:", balances(conn))
    print("Вывод: списание прошло только ОДИН раз, баланс не ушёл в минус.")
    conn.close()


def demo_indexes():
    print()
    print("=" * 60)
    print("3. ИНДЕКСЫ")
    print("=" * 60)
    conn = fresh_db()
    # Наполняем posts 30 000 строк
    conn.executemany(
        "INSERT INTO posts (user_id, title) VALUES (?, ?)",
        [(i % 3 + 1, f"post {i}") for i in range(30000)],
    )
    conn.commit()

    sql = "SELECT COUNT(*) FROM posts WHERE user_id = 2"
    plan_before = conn.execute("EXPLAIN QUERY PLAN " + sql).fetchall()
    t0 = time.perf_counter()
    for _ in range(100):
        conn.execute(sql).fetchone()
    t_before = (time.perf_counter() - t0) * 1000
    print("Без индекса: план запроса:", [r[-1] for r in plan_before])
    print(f"Без индекса: 100 запросов = {t_before:.1f} мс")

    conn.execute("CREATE INDEX idx_posts_user_id ON posts(user_id)")
    plan_after = conn.execute("EXPLAIN QUERY PLAN " + sql).fetchall()
    t0 = time.perf_counter()
    for _ in range(100):
        conn.execute(sql).fetchone()
    t_after = (time.perf_counter() - t0) * 1000
    print("С индексом: план запроса: ", [r[-1] for r in plan_after])
    print(f"С индексом: 100 запросов = {t_after:.1f} мс")
    print("Вывод: SCAN (полное сканирование) -> SEARCH USING INDEX, запрос быстрее.")
    conn.close()


def demo_n_plus_1():
    print()
    print("=" * 60)
    print("4. ПРОБЛЕМА N+1")
    print("=" * 60)
    conn = fresh_db()
    conn.executemany(
        "INSERT INTO posts (user_id, title) VALUES (?, ?)",
        [(1, "a"), (1, "b"), (2, "c"), (3, "d")],
    )
    conn.commit()

    # Плохо: 1 запрос за пользователями + N запросов за их постами
    queries = 0
    users = conn.execute("SELECT id, name FROM users").fetchall()
    queries += 1
    bad_result = {}
    for u in users:
        posts = conn.execute("SELECT title FROM posts WHERE user_id = ?", (u[0],)).fetchall()
        queries += 1
        bad_result[u[1]] = [p[0] for p in posts]
    print(f"N+1 способ: {queries} запроса к БД (1 + N)")

    # Хорошо: один JOIN
    queries = 0
    rows = conn.execute(
        "SELECT u.name, p.title FROM users u LEFT JOIN posts p ON p.user_id = u.id"
    ).fetchall()
    queries += 1
    good_result = {}
    for name, title in rows:
        good_result.setdefault(name, []).append(title)
    print(f"JOIN способ: {queries} запрос к БД")
    assert {k: v for k, v in bad_result.items()} == {k: v for k, v in good_result.items() if v != [None]}
    print("Результаты одинаковые, но JOIN делает 1 запрос вместо N+1.")
    conn.close()


if __name__ == "__main__":
    demo_transactions()
    demo_concurrency()
    demo_indexes()
    demo_n_plus_1()
