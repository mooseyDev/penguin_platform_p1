from fastapi import FastAPI

app = FastAPI(title="penguin service")

@app.get("/health")
def health():
    return {"status": "ok"} # This dict is returned to JSON. 