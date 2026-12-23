import fastapi 

app = fastapi.FastAPI()

@app.get("/")
def ping():
    return {"message": "pong"}
