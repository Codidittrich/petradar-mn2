from collectors.reddit import run as run_reddit
from collectors.craigslist import run as run_craigslist
from db import init_db

if __name__ == "__main__":
    init_db()
    print("Running Reddit collector...")
    run_reddit()
    print("Running Craigslist collector...")
    run_craigslist()
    print("Done.")
