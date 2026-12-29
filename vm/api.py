import secrets

from fastapi import FastAPI, Header, HTTPException
from pydantic import ValidationError

import config
from schemas import Batch, Penguin
from vm.landing import save_batch

from vm.landing import read_batches, save_batch

app = FastAPI(title="penguin service")

def require_key(x_api_key):
    # An unset key in .env must lock everyone out, not let a missing header match it
    if not config.PENGUIN_API_KEY or not x_api_key or not secrets.compare_digest(x_api_key, config.PENGUIN_API_KEY):
        raise HTTPException(status_code=401, detail="missing or wrong API key")

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ingest")
def ingest(batch: Batch, x_api_key: str | None = Header(default=None)):
    
    require_key(x_api_key)

    results = []
    for row in batch.rows:
        try:
            Penguin.model_validate(row)
            errors = None
        except ValidationError as e:
            # "species: Input should be ..." reads better than Pydantic's raw dicts
            errors = [f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}" for err in e.errors()]
        results.append({"record_id": row.get("record_id"), "valid": errors is None,
                        "errors": errors, "data": row})

    seq, duplicate = save_batch(batch.batch_id, results)
    return {
        "batch_id": batch.batch_id,
        "seq": seq,
        "duplicate": duplicate,
        "accepted": sum(r["valid"] for r in results),
        "rejected": sum(not r["valid"] for r in results),
        "rows": [{k: r[k] for k in ("record_id", "valid", "errors")} for r in results],
    }

@app.get("/batches")
def batches(after: int = 0, x_api_key: str | None = Header(default=None)):
    require_key(x_api_key)
    return read_batches(after)