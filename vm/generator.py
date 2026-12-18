from sklearn.model_selection import train_test_split
import config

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

