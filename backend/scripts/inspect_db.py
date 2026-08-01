import sqlite3
conn = sqlite3.connect('library.db')
c = conn.cursor()
rows = list(c.execute("PRAGMA table_info('borrowings')"))
for r in rows:
    print(r)
conn.close()
