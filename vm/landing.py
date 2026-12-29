import json
import threading
from datetime import datetime, timezone

import config

_lock = threading.Lock()

def read_index():
    if not config.LANDING_INDEX.exists():
        return []
    with config.LANDING_INDEX.open() as f:
        return [json.loads(line) for line in f]

def save_batch(batch_id, results):
    with _lock:
        index = read_index()
        for entry in index:
            if entry["batch_id"] == batch_id:
                # A repeat keeps the first copy and reports its number (review Q2)
                return entry["seq"], True

        # The VM's own counter, so the extract watermark never depends on a clock (review Q11)
        seq = len(index) + 1
        received_at = datetime.now(timezone.utc).isoformat()
        stamp = {"seq": seq, "batch_id": batch_id, "received_at": received_at}

        config.LANDING_DIR.mkdir(exist_ok=True)
        # Rows first, index second: a crash in between leaves a file nothing points
        # to, which the next batch overwritesh no rows
        with (config.LANDING_DIR / f"{seq:06d}.jsonl").open("w") as f:
            for r in results:
                f.write(json.dumps(stamp | r) + "\n")
        with config.LANDING_INDEX.open("a") as f:
            f.write(json.dumps(stamp | {"rows": len(results)}) + "\n")

        return seq, False

def read_batches(after):
    # Under the lock, so a reader never sees an index line that is half written
    with _lock:
        batches = []
        for entry in read_index():
            if entry["seq"] > after:
                with (config.LANDING_DIR / f"{entry['seq']:06d}.jsonl").open() as f:
                    # The row list replaces the index's row count
                    batches.append(entry | {"rows": [json.loads(line) for line in f]})
        return batches