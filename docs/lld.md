# Low-Level Design

## Backend Components
- app/main.py: application entry point and router wiring
- app/api/v1/*.py: HTTP route handlers
- app/services/library_service.py: business logic
- app/repositories/*.py: persistence abstractions
- app/models/*.py: ORM models
- app/db/session.py: database session setup

## Data Model
- books: id, title, author, isbn, published_year
- members: id, full_name, email, phone
- borrowings: id, member_id, book_id, borrowed_at, returned_at, is_returned
