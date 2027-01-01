# free-tier-tracker

A tiny, dependency-free command-line tool to track free-tier cloud services,
trial expirations, and renewal dates — so a "free" server never silently
turns into a paid bill.

Built for people who run AI agents and small open-source projects on free
tiers across many providers and need one place to see what expires when.

## Features

- Add services with a renewal/expiry date and a monthly cost after the trial
- List everything sorted by expiry, with days remaining
- Warn about anything expiring within N days (default: 7)
- Plain JSON storage you can read, edit, and version-control
- No dependencies — Python 3.10+ standard library only

## Usage

```bash
# Add a service
python3 tracker.py add "Example Cloud" --expires 2027-01-19 --cost-after 3.00 --note "US number, top up $1 to renew"

# List all tracked services, soonest expiry first
python3 tracker.py list

# Show only services expiring within 14 days
python3 tracker.py check --days 14
```

Data is stored in `~/.free-tier-tracker.json` by default; override with
`--file path/to/data.json` or the `FREE_TIER_TRACKER_FILE` environment
variable.

## Example output

```text
$ python3 tracker.py list
2027-01-19  (29 days)  Example Cloud  $3.00/mo after trial  — US number, top up $1 to renew
```

## Why

Free tiers are great for learning and building, but every provider has a
different clock: trials end, credits expire, idle machines get reclaimed.
This tool keeps those dates visible in one list you actually check.

## Development

```bash
python3 -m unittest discover -s tests
```

## License

MIT — see [LICENSE](LICENSE).
