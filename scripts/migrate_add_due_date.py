import sqlite3

conn = sqlite3.connect('library.db')
c = conn.cursor()
cols = [r[1] for r in c.execute("PRAGMA table_info('borrowings')")]
print('Existing columns:', cols)
if 'due_date' not in cols:
    print('Adding due_date column...')
    c.execute("ALTER TABLE borrowings ADD COLUMN due_date DATETIME NOT NULL DEFAULT (datetime('now'))")
    conn.commit()
    print('Backfilling due_date where possible...')
    try:
        c.execute("UPDATE borrowings SET due_date = datetime(borrowed_at, '+14 days') WHERE borrowed_at IS NOT NULL")
        conn.commit()
        print('Backfill complete.')
    except Exception as e:
        print('Backfill error:', e)
else:
    print('due_date already present.')

conn.close()
