# Bookstore API

A RESTful API built with FastAPI, SQLAlchemy, and Docker.

## Features
- Browse, search, and filter books
- User registration and JWT authentication
- Owners can create, update, and delete their own books
- Paginated results
- Persistent SQLite database

## Requirements
- Docker Desktop

## Run locally

1. Clone the repo:
   git clone git@github.com:sonismcnx/learn-fastapi.git
   cd learn-fastapi

2. Create your .env file:
   cp .env.example .env
   # Edit .env and set a strong SECRET_KEY

3. Start the API:
   docker compose up --build

4. Open the interactive docs:
   http://localhost:8000/docs

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | /books | No | List / search books |
| GET | /books/{id} | No | Get one book |
| POST | /books | Yes | Add a book |
| PUT | /books/{id} | Yes | Update your book |
| DELETE | /books/{id} | Yes | Delete your book |
| POST | /auth/register | No | Create account |
| POST | /auth/login | No | Get JWT token |
