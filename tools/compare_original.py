"""Asks python-dateutil, and writes its answer in the form of compare/main.blood.

Every answer comes with the name of the known difference that shaped it, or None. The places are
marked KNOWN, and README.md describes them.
"""
import datetime
import decimal
import types
from urllib.parse import quote

from dateutil import tz
from dateutil.parser import _parser, isoparser
from dateutil.relativedelta import relativedelta, weekdays

SAFE = "!\"#$&'()*+,-./:;<=>?@[\\]^_`{}~"

FIELDS = (("year", "Y"), ("month", "M"), ("day", "D"), ("weekday", "w"),
          ("hour", "h"), ("minute", "m"), ("second", "s"), ("microsecond", "f"))


def text_field(text):
    return quote(text, safe=SAFE)


def datetime_field(dt):
    return (f"{dt.year:04}-{dt.month:02}-{dt.day:02}T"
            f"{dt.hour:02}:{dt.minute:02}:{dt.second:02}.{dt.microsecond:06}")


def zone_field(tzinfo):
    if tzinfo is None:
        return "-"
    if tzinfo is tz.UTC:
        return "0=UTC"
    # Not utcoffset(): it refuses offsets of a day and more, which the original does build.
    seconds = tzinfo._offset // datetime.timedelta(seconds=1)
    return str(seconds) + ("" if tzinfo._name is None else "=" + text_field(tzinfo._name))


# ---- parse

class RecordingParser(_parser.parser):
    """Keeps what the original found in the text and the zone name it did not understand."""

    def _build_naive(self, res, default):
        self.found = "".join(letter for name, letter in FIELDS if getattr(res, name) is not None)
        return super()._build_naive(res, default)


unknown_names = []
_parser.warnings = types.SimpleNamespace(warn=lambda message, category: unknown_names.append(message.split(" ")[1]))


ENGLISH = RecordingParser(_parser.parserinfo())


def make_parser(case):
    reader = RecordingParser(_parser.parserinfo()) if case.names else ENGLISH
    info = reader.info
    info._year = case.year
    info._century = case.year // 100 * 100
    for (kind, value), text in case.names.items():
        if kind == "m":
            info._months[text.lower()] = value - 1
        else:
            info._weekdays[text.lower()] = value
    return reader


def answer_parse(case):
    reader = make_parser(case)
    unknown_names.clear()
    try:
        result = reader.parse(
            case.raw if case.raw is not None else case.text, default=case.default,
            ignoretz="i" in case.flags, tzinfos=case.zones or None, dayfirst="d" in case.flags,
            yearfirst="y" in case.flags, fuzzy="f" in case.flags, fuzzy_with_tokens="t" in case.flags)
    except decimal.InvalidOperation:
        # KNOWN: above 28 digits before the dot the original leaks an error of `decimal`.
        return "error not-readable", "the original leaks an internal error"
    except _parser.ParserError as error:
        unreadable = error.args[0] in ("Unknown string format: %s", "String does not contain a date: %s")
        return "error not-readable" if unreadable else "error impossible", None
    except UnicodeDecodeError:
        return "error not-readable", None
    except OverflowError:
        return "error overflow", None
    except ValueError as error:
        # KNOWN: above 4300 digits in a month the original cannot even write its own error message.
        if "integer string conversion" not in str(error):
            raise
        return "error impossible", "the original leaks an internal error"
    skipped = ""
    if "t" in case.flags:
        result, tokens = result
        skipped = " skipped" + "".join("|" + text_field(token) for token in tokens)
    zone, known = zone_field(result.tzinfo), None
    if unknown_names:
        # KNOWN: the original warns about an unknown name and drops it; here it is in the result.
        zone, known = "?" + unknown_names[0], "zone name is returned"
    return f"ok {datetime_field(result)} {zone} {reader.found}{skipped}", known


# ---- isoparse

# The original raises ValueError for everything. These messages say that the text has a right form
# and names something that does not exist; all others say that the form is wrong.
IMPOSSIBLE = ("Invalid ordinal day ", "Invalid week: ", "Invalid weekday: ", "Hour may only be 24",
              "Invalid hours in time zone", "year ", "month must be", "day is out of range", "day must be",
              "hour must be", "minute must be", "second must be")


def iso_error(error):
    message = str(error)
    if message == "Invalid minutes in time zone offset":
        # One message for a wrong length and for 60 minutes and more: only then they were read.
        trace = error.__traceback__
        while trace.tb_next:
            trace = trace.tb_next
        return "error impossible" if "minutes" in trace.tb_frame.f_locals else "error not-readable"
    return "error impossible" if message.startswith(IMPOSSIBLE) else "error not-readable"


def answer_iso(case):
    reader = isoparser(sep=case.separator or None)
    try:
        if case.form == "full":
            result = reader.isoparse(case.text)
            return f"ok {datetime_field(result)} {zone_field(result.tzinfo)}", None
        if case.form == "date":
            return f"ok {reader.parse_isodate(case.text)}", None
        if case.form == "time":
            result = reader.parse_isotime(case.text)
            moment = datetime.datetime.combine(datetime.date(1, 1, 1), result)
            return f"ok {datetime_field(moment)} {zone_field(result.tzinfo)}", None
        return f"ok {zone_field(reader.parse_tzstr(case.text))}", None
    except OverflowError:
        return "error overflow", None
    except ValueError as error:
        return iso_error(error), None


# ---- relativedelta

I64 = range(-2 ** 63, 2 ** 63)


class Beyond(Exception):
    pass


class CheckedDelta(relativedelta):
    """Python counts without limit. This notices when a part leaves i64."""

    def __setattr__(self, name, value):
        if type(value) is int and value not in I64:
            raise Beyond
        super().__setattr__(name, value)


def make_delta(parts):
    parts = dict(parts)
    if parts.get("weeks", 0) * 7 not in I64:
        raise Beyond
    if "weekday" in parts:
        day, n = parts["weekday"]
        parts["weekday"] = weekdays[day](n)
    return CheckedDelta(**parts)


def show_delta(d):
    out = [f"{name}={getattr(d, name):+d}" for name in ("years", "months", "days", "leapdays", "hours", "minutes",
                                                        "seconds", "microseconds") if getattr(d, name)]
    for name in ("year", "month", "day", "weekday", "hour", "minute", "second", "microsecond"):
        value = getattr(d, name)
        if name == "weekday" and value is not None:
            value = value(value.n or 1)
        if value is not None:
            out.append(f"{name}={value}")
    # Not d.weeks: it divides as a float, which is wrong for very large numbers.
    weeks = abs(d.days) // 7 * (1 if d.days >= 0 else -1)
    return f"ok {weeks} relativedelta({', '.join(out)})"


def calculate(case):
    a = make_delta(case.a)
    operation = case.operation
    if operation in ("add", "subtract"):
        years = a.years if operation == "add" else -a.years
        if (a.year or case.first.year) + years not in I64:
            raise Beyond
        result = case.first + a if operation == "add" else case.first - a
        return f"ok {datetime_field(result)}"
    if operation == "difference":
        return show_delta(CheckedDelta(case.first, case.second))
    if operation == "make":
        return show_delta(a)
    if operation == "plus":
        return show_delta(a + make_delta(case.b))
    if operation == "minus":
        return show_delta(a - make_delta(case.b))
    if operation == "negated":
        return show_delta(-a)
    if operation == "absolute":
        return show_delta(abs(a))
    return show_delta(a * case.factor)


def answer_delta(case):
    try:
        return calculate(case), None
    except Beyond:
        # KNOWN: parts are i64 here and unlimited in Python.
        return "error overflow", "a part leaves i64"
    except OverflowError:
        return "error overflow", None
    except ValueError:
        return "error impossible", None


ANSWERS = {"parse": answer_parse, "iso": answer_iso, "delta": answer_delta}


def answer(case):
    return ANSWERS[case.reader](case)
