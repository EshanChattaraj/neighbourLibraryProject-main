# Workflow Guide

## Step-by-step workflow
1. Start PostgreSQL and the backend.
2. Use the API to create a book.
3. Create a library member.
4. Record a borrowing transaction.
5. Mark the borrowing as returned.
6. Retrieve borrowings for a member.

## Example API flow
```bash
curl -X POST http://localhost:8000/api/v1/books -H "Content-Type: application/json" -d '{"title":"The Hobbit","author":"J.R.R. Tolkien","isbn":"12345","published_year":1937}'
curl -X POST http://localhost:8000/api/v1/members -H "Content-Type: application/json" -d '{"full_name":"Ada Lovelace","email":"ada@example.com","phone":"123456"}'
curl -X POST http://localhost:8000/api/v1/borrowings -H "Content-Type: application/json" -d '{"member_id":1,"book_id":1}'
```
