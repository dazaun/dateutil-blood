# dateutil for Blood

Reads written dates and times, such as `3rd of Jan 2027 5pm`, and does calendar arithmetic, such as
"the last Friday of next month". It is a port of the date reading part of
[python-dateutil](https://github.com/dateutil/dateutil) 4.0.0 to Blood.

Claude, an AI model, wrote this port. Blood is pre-alpha, and so is this package: version 0.1.0 is made
for Blood 0.0.28, and later versions of Blood may need changes.

The package is pure Blood without dependencies. It has no host rights (`caps: []`): no clock, files,
network or C code. What depends on today or on a place comes from the caller.

## Add it

```sh
blood pkg add github:dazaun/dateutil-blood@v0.1.0 --name dateutil
```

## Example

```blood
namespace app

/// The caller decides what "today" is: this program always starts from 30 December 2026.
priv const TODAY: std.time.DateTime = std.time.DateTime {
    date: std.time.Date { year: 2026, month: 12, day: 30 },
    time: std.time.TimeOfDay { hour: 0, minute: 0, second: 0, nano: 0 },
}

pub fn main() needs { std.sys.Stdio } fails { std.sys.IoError, dateutil.Error } {
    let p = dateutil.parse("3rd of Jan 2027 5pm -0300", TODAY)?
    std.sys.Stdio.write_out("${p.to_iso()}\n")? // 2027-01-03T17:00:00-03:00

    let q = dateutil.parse("03/01/27 10:00 EST", TODAY, dayfirst: true)?
    if q.zone is .Named(name) {
        std.sys.Stdio.write_out("${q.to_iso()} in $name\n")? // 2027-01-03T10:00:00 in EST
    }

    let week = dateutil.isoparse("2027-W01-1T08:30Z")?
    std.sys.Stdio.write_out("${week.to_iso()}\n")? // 2027-01-04T08:30:00+00:00

    // The last Friday of next month.
    let last_friday = dateutil.relativedelta(
        months: 1, day: .Some(31), weekday: .Some(dateutil.NthWeekday { weekday: .Fri, n: -1 }),
    )?
    std.sys.Stdio.write_out("${dateutil.add(TODAY, last_friday)?}\n")? // 2027-01-29T00:00:00

    let step = dateutil.difference(p.datetime, TODAY)?
    std.sys.Stdio.write_out("$step\n")? // relativedelta(days=+4, hours=+17)

    dateutil.parse("tomorrow", TODAY) catch {
        error => {
            std.sys.Stdio.write_out("$error\n")? // not a readable date or time
            return
        }
    }
    std.sys.Stdio.write_out("unreachable\n")?
}
```

## What it has

**`parse(text, default, options)`** reads almost any written form with English names. Parts that the text
leaves out come from `default`.

| Option | Effect |
|---|---|
| `dayfirst` | `01/05/09` is 1 May, not 5 January |
| `yearfirst` | `01/05/09` is a day in 2001, not in 2009 |
| `fuzzy` | skips words that are no part of a date |
| `ignoretz` | leaves the zone out of the result |
| `century_year` | the year that two-digit years are near to; else the year of `default` |
| `zones` | offsets for zone names, in seconds east of UTC |
| `names` | names of months and weekdays besides the English ones |

`parse_with_tokens` is `parse` with `fuzzy` and also answers the skipped pieces of the text.

**`isoparse(text)`** reads only ISO 8601: calendar dates, weeks (`2027-W01-1`), days of the year (`2027-004`),
times and offsets. `isoparse_with_separator` accepts one separator between date and time.
`parse_isodate`, `parse_isotime` and `parse_tzstr` read one part alone.

These readers answer a `Parsed`: the `datetime`, the `zone` (`Unstated`, an `Offset`, or `Named` when only
the name is known), and `found`, which tells the parts of the text from the filled-in ones. `to_iso` writes it
as ISO 8601, without the name of a `Named` zone.

**`relativedelta(...)`** makes a calendar step. Plural parts move a date (`months: 1`), singular parts replace a
part of it (`day: .Some(31)`), and `weekday` goes to the nth such day. `add` and `subtract` apply a step to a
date, `difference` gives the step between two dates. Steps have `plus`, `minus`, `negated`, `absolute`,
`times`, `weeks` and `parts`.

All failures are one `Error`:

- `NotReadable`: the text is not a date or time.
- `ImpossibleDate`: it was read, but there is no such date or time, such as 30 February.
- `Overflow`: a number or the result is out of range. Dates have the years 1 to 9999.

`parse` guesses, as the original does: `10-09-2003` is 9 October, and `1,700` is a day in the year 700. For
texts from machines use `isoparse`, or `std.time.parse_rfc3339` of the standard library.

## Left out

- `rrule`: there is a Blood port, [blood-rrule](https://github.com/AkashPriyadarshii/blood-rrule).
- `tz`: time zone files and the local time zone. Blood's own package `time` reads time zone files.
- `easter` and `utils`.

## What differs from python-dateutil

For the same input the results are meant to be the same, except for these points. The first three
come from having no host rights.

**`parse`**

- The default date is an argument. The original takes today.
- Two-digit years count from `century_year` or the year of the default. The original takes this year.
- A zone name without a known offset is returned as `Zone.Named`. The original first compares it with the
  names of the computer's own zone. If it is none of them, it warns and drops it.
- `zones` holds offsets only, no zone objects or functions.
- The text is a `str`. The original also takes bytes and streams.
- Own names are possible for months and weekdays only, not for the other words of `parserinfo`.
- The original has one `ParserError` for a text it cannot read and for a date that does not exist. Here they
  are two errors.
- With some very long numbers the original leaks an internal error: above 28 digits before the dot
  (`decimal.InvalidOperation`), and above 4300 digits when it writes its message about an impossible month.
  Here these are `NotReadable` and `ImpossibleDate`.
- Nanoseconds of the default stay when the text has no seconds. Python has only microseconds.

**`isoparse`**

- The text is a `str`, not bytes or a stream.
- The original raises `ValueError` for everything. Here the three errors tell the cases apart.
- `parse_tzstr` always answers UTC for a zero offset; there is no `zero_as_utc`.

**`relativedelta`**

- Parts are whole numbers (`i64`). The original also takes fractions such as `days=1.5`, and has
  `normalized` for them. A part that leaves `i64` is an `Overflow`.
- Dates are always `DateTime`; there is no arithmetic with a plain date or a `timedelta`.
- `weekday` is an `NthWeekday`, not a plain number.
- `difference` works in microseconds and drops what is smaller. `add` keeps it.
- `weeks` is exact. The original divides as a float, which is wrong for very large numbers.
- Division is `times(1.0 / n)`. There is no test for "empty": compare with `relativedelta()`.

Letters and digits of other scripts follow the tables of Unicode 15.1, taken from Python 3.13. The original
follows the Python it runs on.

## How it was checked

`compare.py` sends the same inputs to a small program (`compare/`) and to the original, and lists every
difference. The inputs are the examples of the original's tests and generated ones: valid texts with all
options, small changes of them, texts in other scripts, broken and random text, and very long numbers.
The last full run, with seed 1:

| Part | Inputs | Differences | Covered by a rule |
|---|---|---|---|
| `parse` | 212,544 | 0 | 3,503 zone names returned, 265 internal errors of the original |
| ISO 8601 | 81,766 | 0 | none |
| `relativedelta` | 147,065 | 0 | 354 parts that leave `i64` |

The last column counts inputs where the original's answer was translated first, because of a point in the
list above. `tools/compare_original.py` marks these places with `KNOWN`; they are rules, not lists of inputs.
Points that the inputs cannot show, such as fractions in steps, are not part of the comparison.

To test the comparison itself, 54 small bugs were planted one at a time. It found 51 of them. Two changed no
result at all. The last one was a rounding case that no input had; such inputs were added, and now it is
found as well.

To run it with a checkout of python-dateutil (the numbers above are for version 4.0.0), `six` for Python, and
`blood` on the PATH:

```sh
python3 compare.py --original path/to/dateutil
```

A second, separate program with its own inputs compared 1.6 million cases during the work, 400,000 of them on the
final code, also without an unexplained difference.

The tests in Blood hold the cases of the original's tests in groups, the errors, extreme inputs, and
properties such as "a result written as ISO reads the same again". Run them with `blood test`.

## Where to find a rule

| File | Content |
|---|---|
| `src/parse.blood` | the order of the rules, months, zones, the default date |
| `src/lexer.blood` | how a text is cut into words and numbers |
| `src/numeric.blood` | what a number means by its length and neighbours |
| `src/ymd.blood` | which number is the year, the month and the day |
| `src/number.blood` | the values of numbers and fractions |
| `src/words.blood` | the English words |
| `src/isoparse.blood` | ISO 8601 |
| `src/relativedelta.blood` | steps and differences |
| `src/civil.blood` | building a date from unchecked parts |
| `src/unicode.blood` | letters, digits and spaces; its tables come from `tools/gen_unicode.py` |

## License

That of python-dateutil, unchanged: BSD 3-Clause for all of it, and Apache 2.0 as well for its contributions
since December 2017. See [LICENSE](LICENSE).
