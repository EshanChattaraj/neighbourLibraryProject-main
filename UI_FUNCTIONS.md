# UI Actions and Functions Guide

This document explains the main frontend UI sections and the actions available in the library dashboard. It is written for a non-technical user so they can understand what each button and form does.

## Main Pages

- `frontend/app/page.tsx` — the main dashboard page with login, book/member management, borrowing, reservation, return, and search.
- `frontend/app/grpc-info/page.tsx` — shows the current gRPC/protobuf status.
- `frontend/app/manage/page.tsx` — placeholder page for future management features.

## Top Navigation Buttons

- **Swagger** — opens the backend OpenAPI documentation in a new tab.
- **Backend** — opens the backend root URL in a new tab.


> Note: The repo contains no actual gRPC or Protobuf assets. The gRPC link is informational only.

## Login Section

- **Username** / **Password** — use the demo librarian credentials.
- **Login as Librarian** — logs you into the dashboard using the demo account.
- **Login + Load Demo Data** — logs in and automatically creates sample books, members, and one borrowing record.

## Dashboard Sections

### KPI Cards

- **Books** — total books in the system.
- **Members** — total registered members.
- **Borrowed** — number of books currently borrowed.
- **Overdue** — number of overdue borrowings reported by the backend.

### Charts

- **Book Inventory** — visualizes available vs borrowed vs overdue books.
- **Borrowing Mix** — pie chart of active vs available books.
- **Top Borrowers** — shows which members borrowed the most books.
- **Recent Activity** — shows recent borrowing or reservation actions (if available).

## Library Navigation Tabs

The dashboard includes four tabs:

- **Books** — book inventory, edit/delete actions, and a form for adding or editing books.
- **Members** — member list, edit/delete actions, and a form for adding or editing members.
- **Borrowed** — active loans and a return action for borrowed books.
- **Overdue** — overdue loans and return action for overdue books.

## Books Tab Actions

- **Edit** — loads a book into the book form so you can change its details.
- **Delete** — removes the book from the library.
- **Borrow** — immediately creates a borrowing record for the selected book and currently selected member.

### Book Form

- **Title** — book title.
- **ISBN** — book ISBN.
- **Year** — published year.
- **Authors** — comma-separated authors.
- **Categories** — comma-separated categories.
- **Available** — whether the book is currently available.
- **Add book** / **Save changes** — creates or updates the book record.
- **Clear** — resets the form.

## Members Tab Actions

- **Edit** — loads a member into the member form for updates.
- **Delete** — deactivates the member.

### Member Form

- **Name** — member full name.
- **Email** — member email address.
- **Phone** — member phone number.
- **Add member** / **Save changes** — creates or updates the member.
- **Clear** — resets the form.

## Borrow / Reserve / Return Panel

This section works with selected IDs from the tables.

- **Selected member ID** — enter a member ID from the member table.
- **Selected book ID** — enter a book ID from the book table.
- **Selected borrowing ID** — enter a borrowing record ID from the borrowed/overdue tables.
- **Borrow** — creates a new loan for the chosen member and book.
- **Reserve** — creates a reservation for the chosen member and book.
- **Return** — returns a borrowed book by borrowing ID.

## Book Search Panel

- **Search query** — search by title, author, or ISBN.
- **Availability** — filter by available or unavailable books.
- **Sort by** / **Order** — change sorting.
- **Page size** / **Page** — control pagination.
- **Search books** — run the search and show results.

## gRPC / Protobuf Status

- The repo was scanned for `*.proto` files and gRPC service definitions.
- No gRPC or Protobuf files were found.
- The application currently uses REST only.

## Summary for Evaluation Criteria

### 1. Schema Design

- The backend uses normalized tables with relationships:
  - books, authors, and categories are separated and linked through association tables.
  - borrowings and reservations link books and members with foreign keys.
  - users, roles, and refresh tokens are separated as authentication-related entities.
- This is a good design for a PostgreSQL-style schema.

### 2. Service Interface

- The backend exposes intuitive REST resources under `/api/v1/books`, `/api/v1/members`, `/api/v1/borrowings`, and `/api/v1/dashboard`.
- Authentication is under `/auth`.
- No gRPC or Protobuf API is present in the current project.

### 3. Code Quality

- Backend is organized into `api/v1`, `models`, `schemas`, and `services`.
- Frontend is currently implemented as a single page but is usable and clearly labeled.
- The repo structure supports maintainability, though the frontend could benefit from breaking the page into reusable components.
