import sqlite3
conn = sqlite3.connect('library.db')
c = conn.cursor()
for tbl in ('books','members','borrowings','reservations'):
    try:
        r = c.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
    except Exception as e:
        r = f'error: {e}'
    print(tbl, r)
conn.close()
