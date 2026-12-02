"""Checks table for Prompt B (run after generate_data.py)."""
import sqlite3
import subprocess
import sys
import time

con = sqlite3.connect("shop.db")
q = lambda sql: con.execute(sql).fetchall()
one = lambda sql: con.execute(sql).fetchone()[0]

print("Row counts:", {t: one("SELECT COUNT(*) FROM " + t) for t in ("customers", "products", "orders", "order_items")})
print("foreign_key_check rows:", len(q("PRAGMA foreign_key_check")))
print("negative price/qty/total:",
      one("SELECT COUNT(*) FROM order_items WHERE quantity<=0 OR unit_price<=0"),
      one("SELECT COUNT(*) FROM products WHERE price<=0"),
      one("SELECT COUNT(*) FROM orders WHERE total_amount<0"))
print("order dates outside range:", one("SELECT COUNT(*) FROM orders WHERE order_date<'2022-01-01' OR order_date>'2026-10-31'"))
print("order before customer signup:", one("SELECT COUNT(*) FROM orders o JOIN customers c USING(customer_id) WHERE o.order_date < c.signup_date"))
print("orders whose total != sum(items):", one("""
    SELECT COUNT(*) FROM orders o
    JOIN (SELECT order_id, SUM(quantity*unit_price) s FROM order_items GROUP BY order_id) i USING(order_id)
    WHERE ABS(o.total_amount - i.s) > 0.005"""))
print("orders with no items:", one("SELECT COUNT(*) FROM orders WHERE order_id NOT IN (SELECT order_id FROM order_items)"))

n_orders = one("SELECT COUNT(*) FROM orders")
top10 = one("""SELECT SUM(c) FROM (SELECT COUNT(*) c FROM orders GROUP BY customer_id
               ORDER BY c DESC LIMIT 500)""")
print("share of orders from top 500 customers (10%%): %.1f%%" % (100 * top10 / n_orders))
n_items = one("SELECT COUNT(*) FROM order_items")
top20 = one("""SELECT SUM(c) FROM (SELECT COUNT(*) c FROM order_items GROUP BY product_id
               ORDER BY c DESC LIMIT 20)""")
print("share of items from top 20 products: %.1f%%" % (100 * top20 / n_items))
print("cancelled share: %.2f%%" % (100 * one("SELECT COUNT(*) FROM orders WHERE status='cancelled'") / n_orders))
print("customers with no orders: %.2f%%" % (100 * one(
    "SELECT COUNT(*) FROM customers WHERE customer_id NOT IN (SELECT customer_id FROM orders)") / 5000))
print("NULLs: phone", one("SELECT COUNT(*) FROM customers WHERE phone IS NULL"),
      "shipped_date", one("SELECT COUNT(*) FROM orders WHERE shipped_date IS NULL"))
print("extra indexes (non-auto):", q("SELECT name FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_autoindex%'"))
con.close()
