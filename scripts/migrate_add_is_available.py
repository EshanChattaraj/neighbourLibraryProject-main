import sqlite3

conn = sqlite3.connect('library.db')
c = conn.cursor()
cols = [r[1] for r in c.execute("PRAGMA table_info('books')")]
print('Existing book columns:', cols)
if 'is_available' not in cols:
    print('Adding is_available column...')
    c.execute("ALTER TABLE books ADD COLUMN is_available BOOLEAN NOT NULL DEFAULT 1")
    conn.commit()
    print('Backfilling is_available from existing borrowings (if any exists)...')
    try:
        # If a book has an active borrowing, set is_available=0
        c.execute("UPDATE books SET is_available = 0 WHERE id IN (SELECT book_id FROM borrowings WHERE is_returned IS 0)")
        conn.commit()
        print('Backfill complete.')
    except Exception as e:
        print('Backfill error:', e)
else:
    print('is_available already present.')

conn.close()
