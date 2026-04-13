from fastapi import FastAPI

app = FastAPI(title="Bookstore API", version="1.0")

@app.get("/")
def root():
    return {"message": "Welcome to the Bookstore API!"}
