# Progress

## Works
- `parse` and `parse_with_tokens` (src/parse.blood, numeric.blood, ymd.blood, lexer.blood, number.blood, words.blood).
- compare.py for `parse`: no difference outside the known ones.

## Open
- isoparse, relativedelta, tests in Blood, README, BLOOD-NOTES.

## Learned about Blood
- The installed compiler is 0.0.28. `blood check` is quick; `blood build dateutil_compare.main -o .blood-build/compare` takes seconds.
- `-> view T from { x } fails { E }`: `from` stands before `fails`.
- `std.bytes.Bytes` has no `[]`; take `view_of()` first.
- Labels after the other arguments fill the options struct: `dateutil.parse(text, today, dayfirst: true)`.
- This container has half a CPU, so times here are far above those of a normal computer.
