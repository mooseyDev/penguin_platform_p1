# Penguin data platform
A small data platform project that uses a VM on Linux OS to host the entire production service. 

# Set up
```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements-mac.txt
cp .env.example .env    # then fill in the values
python main.py --help
```

# Status

Milestone A1: Skeleton