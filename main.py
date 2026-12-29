import argparse

parser = argparse.ArgumentParser(description="Penguin platform: one entry point for both machines.")
sub = parser.add_subparsers(dest="command", required=True)

# The VM's commands
sub.add_parser("serve", help="[vm] run the HTTPS API (B1)")

gen = sub.add_parser("generate", help="[vm] write a batch of synthetic penguins (B2)")
gen.add_argument("--seed", type=int, required=True)
gen.add_argument("--drift", action="store_true")
send = sub.add_parser("send", help="[mac] post a batch file to /ingest (B3)")
send.add_argument("path")


# The Mac's commands
sub.add_parser("extract", help="[mac] load new batches into raw (C2)")
sub.add_parser("train", help="[mac] train and log to MLflow (E1)")
sub.add_parser("deploy", help="[mac] send the champion to the VM (E3)")
sub.add_parser("score", help="[mac] impute missing sex via /predict (E4)")
sub.add_parser("pipeline", help="[mac] run every step in order (F1)")
sub.add_parser("digest", help="[mac] email the morning summary (F4)")
sub.add_parser("monitor", help="[mac] drift and real accuracy (G1)")
sub.add_parser("rollback", help="[mac] restore the previous champion (G3)")

sub.add_parser("split", help="[mac] split penguins into data/seed.csv and pool.csv (B2)")

args = parser.parse_args()

if args.command == "serve":
    # Imported here so Mac-only commands never load the server
    import uvicorn
    import config
    from vm.api import app

    uvicorn.run(app, host="0.0.0.0", port=config.VM_PORT,
                ssl_certfile=config.CERT_FILE, ssl_keyfile=config.KEY_FILE)

elif args.command == "split":
    from vm.generator import split
    split()

elif args.command == "generate":
    from vm.generator import generate
    generate(args.seed, drift=args.drift)

elif args.command == "send":
    import json
    import ssl
    import httpx
    import config

    batch = json.loads(open(args.path).read())
    ctx = ssl.create_default_context(cafile=config.CA_FILE)
    r = httpx.post(f"{config.VM_URL}/ingest", json=batch,
                   headers={"x-api-key": config.PENGUIN_API_KEY}, verify=ctx)
    print(r.status_code)
    print(json.dumps(r.json(), indent=2))

else:
    print(f"{args.command}: not built yet") 