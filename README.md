# tally

A one-file expense ledger. One CSV, three commands.

```
tally add 250 food "lunch"
tally add 60 travel
tally list
tally report
tally report --month 2026-12
```

## What it does

- `add <amount> <category> [note]` — appends one line to `~/.tally.csv` (or `$TALLY_FILE`)
- `list [--month YYYY-MM] [--last N]` — the entries, newest last
- `report [--month YYYY-MM]` — totals by category with a share bar, and the grand total

No dependencies: `csv`, `argparse`, `datetime` — all standard library.

## Example

```
$ tally report

  category        amount   share
  ------  ------------  ------
  rent        1,200.00   77.2%  ███████████████
  food          295.00   19.0%  ████
  travel         60.00    3.9%  █
  ------  ------------  ------
  total       1,555.00
```

## License

MIT
