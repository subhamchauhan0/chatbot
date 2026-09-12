from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def stFunction():
    return {"message":'this is fast api'}