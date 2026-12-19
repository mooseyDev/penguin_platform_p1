from sklearn.model_selection import train_test_split
import config
import json
import numpy as np
import pandas as pd

def split():
    import seaborn as sns
    df = sns.load_dataset("penguins")
    # This step was added to create ID's
    df.insert(0, "penguin_id", range(1, len(df) +1))
    # This generator will artificailly create its own gaps, so for now, we will drop any NaN's. 
    df = df.dropna()

    seed, pool = train_test_split(df, train_size = config.SEED_SIZE,
                                  stratify=df['species'],
                                  random_state=config.RANDOM_STATE)

    config.DATA_DIR.mkdir(exist_ok=True)
    seed.sort_values("penguin_id").to_csv(config.SEED_FILE, index = False)
    pool.sort_values("penguin_id").to_csv(config.POOL_FILE, index = False)
    print(f"seed: {len(seed)} rows, pool: {len(pool)} rows")

def generate(seed, n=20, drift=False):
    # Create some RNG for the random_state
    rng = np.random.default_rng(seed)
    pool = pd.read_csv(config.POOL_FILE)

    # Create batches with batch ids
    # Drift tilts the colony towards Gentoo, so G1 has a real change to detect
    weights = pool["species"].map({"Gentoo": 4}).fillna(1) if drift else None
    batch = pool.sample(n=n, replace=True, weights=weights, random_state=rng).reset_index(drop=True)
    # Its own ID, or B3 would discard a drifted batch as a repeat of the normal one
    batch_id = f"gen-{seed}-drift" if drift else f"gen-{seed}"
    # Spaces in an ID break URLs, shell commands and joins
    # batch.insert(0, "record_id", [f"{batch_id} - {i:03d}" for i in range(n)])
    # corrected
    batch.insert(0, "record_id", [f"{batch_id}-{i:03d}" for i in range(n)])

    # Create some jitter so each bird is unique
    batch["bill_length_mm"] = (batch["bill_length_mm"] + rng.normal(0, 1.0, n)).round(1)
    batch["bill_depth_mm"] = (batch["bill_depth_mm"] + rng.normal(0, 0.5, n)).round(1)
    batch["flipper_length_mm"] = (batch["flipper_length_mm"] + rng.normal(0, 3, n)).round()
    batch["body_mass_g"] = (batch["body_mass_g"] + rng.normal(0, 100, n)).round(-1)
    if drift:
        # Heavier birds: drift inside a feature, not just in the species mix
        batch["body_mass_g"] += 300

    # hold back the ground truth 
    truth = batch[["record_id", "penguin_id", "sex"]]
    rows = batch.drop(columns=["penguin_id"])

    # Random missing is 8%, however, light birds missing 30%.
    at_random = rng.random(n) < 0.08
    light = (rows["body_mass_g"] < 3500) & (rng.random(n) < 0.3)
    rows.loc[at_random | light, "sex"] = None

    # Hypothetically: One island's scale is broken, so mass goes missing on Dream sometimes.
    dream = (rows["island"] == "Dream") & (rng.random(n) < 0.4)
    rows.loc[dream, "body_mass_g"] = None

    # Bad values for B3's validation: a dead flipper sensor and a mistyped species
    rows.loc[rng.random(n) < 0.05, "flipper_length_mm"] = 0
    typo = rng.random(n) < 0.05
    rows.loc[typo, "species"] = rows.loc[typo, "species"].str.lower() + " "

    # The same record sent twice, as a flaky network would
    dupes = rows[rng.random(n) < 0.05]
    rows = pd.concat([rows, dupes], ignore_index=True)

    # Create the payload and print the truth to csv so it can be checked later
    config.OUTBOX_DIR.mkdir(exist_ok=True)
    payload = {"batch_id": batch_id, "rows": json.loads(rows.to_json(orient="records"))}
    (config.OUTBOX_DIR / f"{batch_id}.json").write_text(json.dumps(payload, indent=2))
    truth.to_csv(config.OUTBOX_DIR / f"{batch_id}.truth.csv", index=False)
    print(f"{batch_id}: {len(rows)} rows, {len(dupes)} duplicated")