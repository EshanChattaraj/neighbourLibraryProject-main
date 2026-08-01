# Architecture Overview

## System Context
The Neighborhood Library Management System is a monolithic web application with:
- A FastAPI backend serving REST APIs
- A PostgreSQL database for persistence
- A Next.js frontend for basic interaction
- Docker Compose for local orchestration

## Components
1. API Layer
   - Handles HTTP requests and validation
2. Service Layer
   - Implements business logic for books, members, and borrowings
3. Repository Layer
   - Encapsulates database interaction
4. Persistence Layer
   - SQLAlchemy ORM with PostgreSQL

## Workflow
1. Staff creates or updates books and members through the API.
2. Borrowings are recorded when a member checks out a book.
3. Returns update the borrowing record and mark it as completed.
4. The frontend can display service status and interact with the API.
