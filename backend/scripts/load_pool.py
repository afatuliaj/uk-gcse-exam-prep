"""Load authored question pools into the configured database (Railway or the local mock).

Usage (from the backend/ directory):
    python scripts/load_pool.py                      # loads every data/pools/*.json
    python scripts/load_pool.py data/pools/x.json    # loads specific files
"""
import asyncio
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import db  # noqa: E402
from services.pools import POOLS_DIR, load_pool  # noqa: E402


async def main(patterns):
    database = db.connect()
    files = []
    for p in patterns:
        files.extend(sorted(glob.glob(p)))
    if not files:
        print("No pool files found.")
        return
    for path in files:
        with open(path, encoding="utf-8") as f:
            pool = json.load(f)
        res = await load_pool(database, pool)
        print(f"  {os.path.basename(path)}: {res['count']} questions, "
              f"{res['total_marks']} marks  ->  {res['topic']} ({res['topic_id'][:8]}…)")
    await db.close()


if __name__ == "__main__":
    args = sys.argv[1:] or [os.path.join(POOLS_DIR, "*.json")]
    asyncio.run(main(args))
