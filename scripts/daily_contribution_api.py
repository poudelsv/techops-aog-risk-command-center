"""Daily automation (GitHub API version): one run per day, random N batches.

Each run picks N = randint(20, 60), generates N small synthetic AOG risk
snapshot batches under data/daily/YYYY-MM-DD/, and creates one GitHub commit
per batch via the Git Data API (helper
~/workspace/custom-connectors/custom.github/bin/github.py). No `git push`
is used: git push over https to github.com is not available from this VM
(only api.github.com is a registered host), so all remote writes go through
the API. Idempotent per day: if .daily_run_log.json already records today,
exit 0 with no new commits. All generated data is SYNTHETIC sample data,
not real airline records.

Prerequisite: the repo poudelsv/techops-aog-risk-command-center must already
exist on GitHub. If it does not, this script refuses to run.

Dry run (no files, no API calls): python3 scripts/daily_contribution_api.py --dry-run
"""
import csv
import json
import random
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / ".daily_run_log.json"
sys.path.insert(0, str(Path.home() / "workspace/custom-connectors/custom.github/bin"))
import github as gh  # noqa: E402

OWNER = "poudelsv"
REPO = "techops-aog-risk-command-center"
BRANCH = "main"
CAUSES = ["Defect awaiting part", "Maintenance overrun",
          "Defect awaiting maintenance slot", "Part stockout", "Crew/ops constraint"]


def main():
    dry_run = "--dry-run" in sys.argv
    today = date.today().isoformat()
    if LOG.exists():
        try:
            if json.loads(LOG.read_text()).get("last_run_date") == today:
                print(f"already ran today ({today}); nothing to do")
                return 0
        except json.JSONDecodeError:
            pass
    rng = random.Random()
    n = rng.randint(20, 60)
    if dry_run:
        print(f"dry-run: would create {n} batch commits for {today} (no files, no API calls)")
        return 0
    status, repo = gh.get_repo(OWNER, REPO)
    if status != 200:
        print(f"ERROR: repo {OWNER}/{REPO} not accessible ({status}): {repo}. "
              "Create it on GitHub first; refusing to run.", file=sys.stderr)
        return 1
    day_dir = ROOT / "data" / "daily" / today
    day_dir.mkdir(parents=True, exist_ok=True)
    for i in range(1, n + 1):
        tail = f"T-{rng.randint(1, 24):02d}"
        station = f"STA-{chr(ord('A') + rng.randint(0, 11))}"
        cause = rng.choice(CAUSES)
        hours = round(max(4.0, min(72.0, rng.gauss(26, 14))), 1)
        score = round(rng.uniform(10, 95), 1)
        batch = day_dir / f"batch_{i:02d}.csv"
        with open(batch, "w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["snapshot_date", "tail_id", "station_id", "aog_risk_score",
                         "risk_band", "cause", "grounded_hours", "synthetic"])
            wr.writerow([today, tail, station, score,
                         "High" if score >= 60 else ("Medium" if score >= 35 else "Low"),
                         cause, hours, "yes"])
        rel = str(batch.relative_to(ROOT))
        sha, _ = gh.commit_files(OWNER, REPO, BRANCH,
                                  f"data: synthetic daily batch {i}/{n} - AOG risk snapshot "
                                  f"({tail} @ {station}, score {score}) [{today}]",
                                  [(rel, str(batch))])
        print(f"batch {i}/{n}: commit {sha[:7]}")
    LOG.write_text(json.dumps({"last_run_date": today, "batches": n}, indent=2))
    sha, _ = gh.commit_files(OWNER, REPO, BRANCH,
                             f"chore: daily run log for {today} ({n} batches)",
                             [(".daily_run_log.json", str(LOG))])
    print(f"done: {n} batch commits + run-log commit {sha[:7]} via API ({today})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
