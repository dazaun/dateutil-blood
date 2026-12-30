"""Makes the inputs of compare.py: the examples of the original's tests, and generated ones."""
import ast
import datetime
import os
import random
from urllib.parse import quote

from tools.compare_original import SAFE, datetime_field, text_field

# Generated inputs per part; the examples of the tests come on top.
TOTALS = {"parse": 200_000, "iso": 40_000, "delta": 120_000}

THIS_YEAR = datetime.date.today().year


class ParseCase:
    reader = "parse"

    def __init__(self, text, flags="", default=datetime.datetime(2003, 9, 25), year=THIS_YEAR,
                 zones=None, names=None, raw=None):
        self.text, self.flags, self.default, self.year = text, flags, default, year
        self.zones, self.names, self.raw = zones or {}, names or {}, raw

    def line(self):
        zones = ",".join(f"{name}={seconds}" for name, seconds in self.zones.items())
        names = ",".join(f"{kind}{value}={quote(text, safe='')}" for (kind, value), text in self.names.items())
        text = quote(self.raw, safe=SAFE) if self.raw is not None else text_field(self.text)
        return "\t".join(["parse", self.flags, datetime_field(self.default), str(self.year), zones, names, text])

    def describe(self):
        return (f"parse({(self.raw if self.raw is not None else self.text)!r}, flags={self.flags!r}, "
                f"default={self.default}, year={self.year}, zones={self.zones}, names={self.names})")


# ---- the examples of the original's tests

def strings_of(path):
    """Every text in a test file. Texts with strftime or format fields are filled in."""
    with open(path, encoding="utf-8") as file:
        tree = ast.parse(file.read())
    dates = [datetime.datetime(2003, 9, 25, 10, 36, 28, 123456), datetime.datetime(2010, 9, 3),
             datetime.datetime(2016, 2, 29, 23, 59, 59, 999999), datetime.datetime(1996, 1, 1)]
    numbers = [(2017, 10, 1), (2004, 53, 7), (2009, 1, 2), (2016, 60, 3), (2017, 365, 1), (2016, 366, 1)]
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)):
            text = node.value if isinstance(node.value, str) else node.value.decode("utf-8", "replace")
            yield text
            if "%" in text:
                yield from (date.strftime(text) for date in dates)
            if "{" in text:
                for values in numbers:
                    try:
                        yield text.format(*values)
                    except (IndexError, KeyError, ValueError):
                        pass


def parse_examples(tests):
    texts = list(dict.fromkeys(strings_of(os.path.join(tests, "test_parser.py"))))
    date = datetime.datetime(1900, 1, 1)
    for _ in range(200):  # testIncreasingCTime and testIncreasingISOFormat
        texts += [date.ctime(), date.isoformat()]
        date += datetime.timedelta(days=397, seconds=3661)
    import itertools
    for separator in "-. /":  # TestFormat.test_ybd
        for month in ("%b", "%B"):
            for order in itertools.permutations(["%Y", month, "%d"]):
                texts.append(datetime.datetime(2003, 9, 25).strftime(separator.join(order)))
    zones = {"BRST": -10800, "UTC": -28800, "EST": -18000}
    names = {("m", 9): "Сентябрь", ("m", 1): "Foo", ("w", 5): "Sa", ("w", 0): "Montag"}
    for text in texts:
        for flags in ("", "d", "y", "dy", "f", "t", "i", "dt", "yf", "dyti"):
            yield ParseCase(text, flags)
        yield ParseCase(text, "", zones=zones)
        yield ParseCase(text, "t", zones=zones, names=names)
        yield ParseCase(text, "", default=datetime.datetime(2010, 1, 31))
        yield ParseCase(text, "", raw=text.encode("utf-8", "replace"))


# ---- generated texts for parse

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Sept", "Oct", "Nov", "Dec",
          "January", "February", "March", "April", "June", "July", "August", "September", "October",
          "November", "December"]
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun", "Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday", "Saturday", "Sunday"]
ZONES = ["Z", "z", "UTC", "GMT", "EST", "BRST", "PDT", "CEST", "A", "AM", "ABCDE", "ABCDEF", "utc", "est", "Utc"]
FILLERS = ["at", "on", "and", "ad", "m", "t", "of", "st", "nd", "rd", "th", "T", "AD", "Of", "a", "p", "am", "pm"]
WORDS = ["today", "is", "nan", "inf", "infinity", "Infinity", "NaN", "snan", "h", "hours", "minute", "s", "sec",
         "exactly", "Tues", "x", "e", "E5", "é", "ß", "K", "İ", "中", "ª", "Ⅷ", "١", "²", "½", "①", "٣", "७", "１", "𝟗"]
SEPARATORS = ["-", "/", ".", " ", ",", ":", ", ", "  ", "", "T", "'", ";", "+", "_", "(", ")", "\t", "\n",
              "\u00a0", "\u2009", "\u3000", "\x1c", "\x00", "–", "−", "۔"]
SCRIPTS = "٠۰߀०০੦૦୦௦౦೦൦๐໐༠၀０𝟎𝟘𝟬𞥐"


def number(r):
    kind = r.random()
    if kind < 0.6:
        return str(r.randint(0, 31)).zfill(r.choice([1, 2, 2]))
    if kind < 0.8:
        return str(r.randint(0, 9999)).zfill(r.choice([1, 3, 4]))
    if kind < 0.93:
        return "".join(r.choice("0123456789") for _ in range(r.randint(1, 15)))
    if kind < 0.99:
        return "".join(r.choice("0123456789") for _ in range(r.randint(1, 45)))
    return r.choice("0129") * r.choice([27, 28, 29, 4299, 4300, 4301]) + r.choice(["", "0", "4"])


def fraction(r):
    kind = r.random()
    if kind < 0.6:
        return "".join(r.choice("0123456789") for _ in range(r.randint(1, 9)))
    if kind < 0.8:
        return "".join(r.choice("0123456789") for _ in range(r.randint(25, 34)))
    if kind < 0.85:  # 28 digits and a 5, a tie, just below a whole number of sixtieths
        whole, zeros = r.randint(1, 19) * 5, r.choice(["", "0"])
        return zeros + str(whole * 10 ** 27 - 5).zfill(29) + r.choice(["", "0", "1"])
    # Near a whole number of sixtieths, where the rounding to 28 digits shows.
    digits = str((r.randint(0, 60) * 10 ** 45) // 60 + r.randint(-2, 2) * 10 ** r.randint(0, 20))
    return digits.replace("-", "").zfill(45)[:r.randint(1, 45)]


def valid_date(r):
    y, m, d = r.randint(1, 9999) if r.random() < 0.2 else r.randint(1900, 2100), r.randint(1, 12), r.randint(1, 31)
    if r.random() < 0.8:
        d = min(d, 28)
    name = r.choice([MONTHS[r.randrange(24)], datetime.date(2000, m, 1).strftime("%b")])
    s = r.choice(["-", "/", ".", " ", "-", "/"])
    short = f"{y % 100:02}"
    return r.choice([
        f"{y:04}{s}{m:02}{s}{d:02}", f"{m:02}{s}{d:02}{s}{y:04}", f"{d:02}{s}{m:02}{s}{y:04}", f"{m}{s}{d}{s}{short}",
        f"{short}{s}{m:02}{s}{d:02}", f"{y:04}{m:02}{d:02}", f"{short}{m:02}{d:02}", f"{d}{s}{name}{s}{y:04}",
        f"{name}{s}{d}{s}{y:04}", f"{y:04}{s}{name}{s}{d}", f"{name}{s}{d}{s}{short}", f"{d}{s}{name}{s}{short}",
        f"{name} {d}, {y}", f"{d} {name} {y}", f"{r.choice(WEEKDAYS)}, {d} {name} {y}", f"{name} {d}", f"{name} {y}",
        f"{d}{r.choice(['st', 'nd', 'rd', 'th'])} of {name} {y}", f"{name} of {short}", f"{name} of {y}", f"{name}-{d}",
        f"{y}", f"{name}", f"{r.choice(WEEKDAYS)}", f"{m}{s}{d}", f"{d}{name}{y}", f"{r.choice(WEEKDAYS)} {name} {d}",
        f"{d} {short} {name}", f"{y} {name} {d}", f"{name} {y} {d}{r.choice(WEEKDAYS)}", f"'{short} {name} {d}", ""])


def valid_time(r):
    h, m, s = r.randint(0, 23), r.randint(0, 59), r.randint(0, 59)
    half = r.choice(["am", "pm", "AM", "PM", "a.m.", "p.m.", "a", "p", "A.M"])
    twelve = r.randint(0, 13)
    f = fraction(r)
    return r.choice([
        f"{h:02}:{m:02}", f"{h:02}:{m:02}:{s:02}", f"{h:02}:{m:02}:{s:02}.{f}", f"{h:02}:{m:02}:{s:02},{f}",
        f"{h:02}{m:02}", f"{h:02}{m:02}{s:02}", f"{h:02}{m:02}{s:02}.{f}", f"{h:02}", f"{twelve}{half}", f"{twelve} {half}",
        f"{twelve}:{m:02}{half}", f"{twelve}:{m:02} {half}", f"{twelve}:{m:02}:{s:02} {half}", f"{h}h", f"{h}h{m}m{s}s",
        f"{h} h {m} m {s} s", f"{h}h{m}", f"{h} h {m}", f"{m}m{s}", f"{h}.{f}h", f"{m}.{f}m", f"{s}.{f}s", f"{h}:{m}.{f}",
        f"{h} hours {m} minutes {s} seconds", f"{h}h{m}.{f}", f"{m} m {s}.{f}", f"{h:02}:{m:02}:", ""])


def valid_zone(r):
    h, m = r.randint(0, 14), r.choice([0, 0, 30, 45, 59, 60, 99])
    sign = r.choice("+-")
    name = r.choice(ZONES)
    offset = r.choice([f"{sign}{h:02}:{m:02}", f"{sign}{h:02}{m:02}", f"{sign}{h:02}", f"{sign}{h}", f"{sign}{number(r)}",
                       f"{sign}{number(r)}:{m}"])
    return r.choice(["", "", "", name, " " + name, offset, " " + offset, f" {name}{offset}", f" {offset} ({name})",
                     f"{offset} ({name})", f"{offset},({name})", f" {offset} {name}"])


def valid_text(r):
    date, clock = valid_date(r), valid_time(r)
    joint = r.choice([" ", " ", "T", ", ", " at ", "", " t ", "  "])
    text = date + joint + clock + valid_zone(r) if r.random() < 0.8 else clock + valid_zone(r) + joint + date
    if r.random() < 0.15:
        text = r.choice(["Today is ", "I am here on ", "(", "a ", "http://x.y/"]) + text
    if r.random() < 0.15:
        text += r.choice([" with", ".", " a", " exactly 12 h", " or so, m", ")", " AM/PM", " the 3rd"])
    return text


def pieces(text):
    """Cuts a text into letters, digits and single characters."""
    out = []
    for c in text:
        kind = "a" if c.isalpha() else "0" if c.isdigit() else ""
        if out and kind and out[-1][0] == kind:
            out[-1][1] += c
        else:
            out.append([kind, c])
    return [piece for _, piece in out]


def change(r, text):
    """One small change: swapped, missing or doubled parts, other separators, case, digits or spaces."""
    parts = pieces(text)
    if not parts:
        return number(r)
    i, j = r.randrange(len(parts)), r.randrange(len(parts))
    kind = r.randrange(12)
    if kind == 0:
        parts[i], parts[j] = parts[j], parts[i]
    elif kind == 1:
        del parts[i]
    elif kind == 2:
        parts.insert(j, parts[i])
    elif kind == 3:
        others = [k for k, part in enumerate(parts) if not part.isalnum()] or [i]
        parts[r.choice(others)] = r.choice(SEPARATORS)
    elif kind == 4:
        parts[i] = r.choice([str.upper, str.lower, str.title, str.swapcase])(parts[i])
    elif kind == 5:
        zero = ord(r.choice(SCRIPTS))
        only = r.random() < 0.5
        parts = [p if only and k != i else "".join(chr(zero + int(c)) if c in "0123456789" else c for c in p)
                 for k, p in enumerate(parts)]
    elif kind == 6:
        parts = [r.choice(["\u00a0", "\u2003", "\t", "\u3000", "\x1f", "\u200b"]) if p == " " else p for p in parts]
    elif kind == 7:
        parts.insert(i, r.choice(SEPARATORS))
    elif kind == 8:
        parts.insert(i, r.choice(FILLERS + WORDS))
    elif kind == 9:
        parts[i] = r.choice(MONTHS + WEEKDAYS + ZONES + FILLERS + WORDS)
    elif kind == 10:
        parts[i] = number(r)
    else:
        at = r.randrange(len(text))
        return text[:at] + r.choice([text[at] * 2, "", chr(r.randrange(1, 128)), r.choice("²٣.,:-+")]) + text[at + 1:]
    return "".join(parts)


def long_text(r):
    """Numbers at the limits of Python's int and of the leap year rule, where a date may have them."""
    n = r.choice(["4", "0", "1"]) + "".join(r.choice("0123456789") for _ in range(r.choice([3, 9, 20, 40, 4298, 4299, 4300])))
    n = r.choice([n, n[:-2] + "00", str(int(n[:20]) * 400), str(r.randint(2 ** 31 - 3, 2 ** 31 + 2))])
    return r.choice(["Feb {} 29", "29 Feb {}", "Feb {}", "1-2-{}", "{}", "Jan-{}", "Jan of {}", "10:00 +{}:00", "{}:00",
                     "{}h", "Feb {}-29", "10:{}", "10:00:{}", "{}.5 Feb 29", "Feb {} 29Mon", "29Feb{}", "10:00 +1:{}"]).format(n)


def random_text(r):
    kind = r.random()
    if kind < 0.05:
        return long_text(r)
    if kind < 0.06:  # 100 is a year as a text, but not as a number
        return f"{r.randint(98, 2100)} {r.choice(['100', '100.0', '100.5', '101'])}{r.choice([' 3', ' Jan', '', '-1'])}"
    if kind < 0.6:  # parts of dates in any order
        makers = [lambda: number(r), lambda: number(r), lambda: r.choice(SEPARATORS), lambda: r.choice(SEPARATORS),
                  lambda: r.choice(MONTHS + WEEKDAYS), lambda: r.choice(FILLERS + ZONES), lambda: r.choice(WORDS),
                  lambda: number(r) + "." + fraction(r)]
        return "".join(r.choice(makers)() for _ in range(r.randint(1, 10)))
    if kind < 0.8:  # few characters, so that rare states of the tokenizer are met
        return "".join(r.choice("a1.,:-+ hm2A") for _ in range(r.randint(1, 12)))
    if kind < 0.9:
        return "".join(chr(r.randrange(128)) for _ in range(r.randint(0, 20)))
    points = (r.choice([r.randrange(0x80, 0x3000), r.randrange(0x110000), r.randrange(48, 58), r.randrange(0x10000, 0x20000)])
              for _ in range(r.randint(1, 8)))
    return "".join(chr(c) for c in points if not 0xD800 <= c < 0xE000)


def text_for_parse(r):
    kind = r.random()
    if kind < 0.35:
        return valid_text(r)
    if kind < 0.8:
        text = valid_text(r)
        for _ in range(r.choice([1, 1, 1, 2, 3])):
            text = change(r, text)
        return text
    return random_text(r)


def random_datetime(r):
    if r.random() < 0.6:
        return datetime.datetime(2003, 9, 25)
    if r.random() < 0.1:
        return r.choice([datetime.datetime.min, datetime.datetime.max, datetime.datetime(9999, 12, 28)])
    year = r.choice([r.randint(1, 9999), r.randint(1990, 2030)])
    first = datetime.datetime(year, r.randint(1, 12), 1)
    day = r.choice([1, 28, 29, 30, 31, r.randint(1, 31)])
    while True:
        try:
            date = first.replace(day=day)
            break
        except ValueError:
            day -= 1
    if r.random() < 0.3:
        return date
    return date.replace(hour=r.randint(0, 23), minute=r.randint(0, 59), second=r.randint(0, 59),
                        microsecond=r.choice([0, 999999, r.randrange(1000000)]))


def parse_case(r):
    flags = "".join(flag for flag, share in (("d", .3), ("y", .3), ("f", .2), ("t", .25), ("i", .1)) if r.random() < share)
    zones, names, raw = {}, {}, None
    if r.random() < 0.2:
        zones = {r.choice(["BRST", "EST", "UTC", "GMT", "Z", "ABCDE"]): r.choice([0, -10800, 3600, 5, -99999])}
    if r.random() < 0.05:
        names = {("m", r.randint(1, 12)): r.choice(["Сентябрь", "foo", "x", "é"]), ("w", r.randint(0, 6)): r.choice(["Sa", "Ñu"])}
    text = text_for_parse(r)
    if names and r.random() < 0.7:
        text = text.replace(r.choice(MONTHS[:12]), r.choice([str.upper, str.lower, str])(r.choice(list(names.values()))))
    if r.random() < 0.01:
        raw = text.encode("utf-8")
        at = r.randint(0, len(raw))
        raw = raw[:at] + bytes([r.randrange(128, 256)]) + raw[at:]
    year = THIS_YEAR if r.random() < 0.7 else r.choice([100, 149, 150, 1949, 1950, 2000, 2049, 2050, 2099, r.randint(100, 9999)])
    return ParseCase(text, flags, random_datetime(r), year, zones, names, raw)


# ---- isoparse

class IsoCase:
    reader = "iso"

    def __init__(self, text, form="full", separator=""):
        self.text, self.form, self.separator = text, form, separator

    def line(self):
        return "\t".join(["iso", self.form, self.separator, text_field(self.text)])

    def describe(self):
        return f"iso {self.form}({self.text!r}, separator={self.separator!r})"


def iso_examples(tests):
    texts = list(dict.fromkeys(strings_of(os.path.join(tests, "test_isoparser.py"))))
    texts += strings_of(os.path.join(tests, "test_parser.py"))
    offsets = ["", "Z", "-05:00", "-0500", "+23:00", "-23", "+11:30", "-1215", "+1002"]
    texts += [text + offset for text in texts[:400] for offset in offsets[1:]]
    # The tests build their texts from formats: every date with every time and zone.
    moment = datetime.datetime(2016, 2, 29, 6, 14, 30, 123456)
    for date in ("%Y%m%d", "%Y-%m-%d", "%Y-%m", "%Y", "%G-W%V-%u", "%GW%V%u", "%G-W%V", "%Y-%j", "%Y%j"):
        for time in ("%H", "%H%M", "%H:%M", "%H%M%S", "%H:%M:%S", "%H:%M:%S.%f", "%H%M%S,%f"):
            for separator in "T a_-":
                texts += [moment.strftime(date + separator + time) + offset for offset in offsets]
    for text in texts:
        for form in ("full", "date", "time", "zone"):
            yield IsoCase(text, form)
        yield IsoCase(text, "full", "T")
        yield IsoCase(text, "full", "C")


def off(r, low, high):
    """Mostly from low to high, sometimes just outside."""
    return r.randint(low, high) if r.random() < 0.93 else r.choice([low - 1, high + 1, high + 2, 99, 0])


def iso_date(r):
    y = off(r, 1, 9999) % 10000 if r.random() < 0.3 else r.randint(1890, 2110)
    dash = r.choice(["-", ""])
    m, d = max(off(r, 1, 12), 0), max(off(r, 1, 31), 0)
    week, day, ordinal = max(off(r, 1, 53), 0), max(off(r, 1, 7), 0) % 10, r.choice([r.randint(1, 365), 59, 60, 365, 366, 367, 0])
    return r.choice([f"{y:04}{dash}{m:02}{dash}{d:02}"] * 4 + [
        f"{y:04}", f"{y:04}-{m:02}", f"{y:04}{dash}W{week:02}", f"{y:04}{dash}W{week:02}{dash}{day}",
        f"{y:04}{dash}{ordinal:03}", f"{r.choice([1, 9999]):04}{dash}W{r.choice([1, 52, 53])}{dash}{day}"])


def iso_time(r):
    colon = r.choice([":", ""])
    h, m, s = max(off(r, 0, 24), 0), max(off(r, 0, 59), 0), max(off(r, 0, 59), 0)
    if h == 24 and r.random() < 0.8:
        m, s = 0, 0
    f = r.choice(["0", "000000", fraction(r), fraction(r)[:6]])
    return r.choice([f"{h:02}", f"{h:02}{colon}{m:02}", f"{h:02}{colon}{m:02}{colon}{s:02}",
                     f"{h:02}{colon}{m:02}{colon}{s:02}{r.choice('.,')}{f}"])


def iso_zone(r):
    h, m, sign, colon = max(off(r, 0, 23), 0), r.choice([0, 0, 30, 59, 60]), r.choice("+-"), r.choice([":", ""])
    return r.choice(["", "Z", "z", f"{sign}{h:02}", f"{sign}{h:02}{colon}{m:02}", f"{sign}00{colon}00"])


def iso_case(r):
    form = r.choice(["full", "full", "full", "date", "time", "zone"])
    if form == "full":
        text = iso_date(r) + (r.choice("TTTT _-W:Z5") + iso_time(r) + iso_zone(r) if r.random() < 0.8 else "")
    else:
        text = {"date": iso_date, "time": lambda r: iso_time(r) + iso_zone(r), "zone": iso_zone}[form](r)
    kind = r.random()
    if kind < 0.4:
        text = change(r, text)
    elif kind < 0.5:
        text = "".join(r.choice("0123456789-:.,TWZ+ 012") for _ in range(r.randint(0, 14)))
    return IsoCase(text, form, r.choice(["", "", "", "T", " ", "C"]) if form == "full" else "")


# ---- relativedelta

RELATIVE = ("years", "months", "weeks", "days", "hours", "minutes", "seconds", "microseconds", "leapdays")
ABSOLUTE = {"year": (1, 9999), "month": (1, 12), "day": (1, 31), "hour": (0, 23), "minute": (0, 59),
            "second": (0, 59), "microsecond": (0, 999999)}
OPERATIONS = ("add", "subtract", "difference", "make", "plus", "minus", "negated", "absolute", "times")


class DeltaCase:
    reader = "delta"

    def __init__(self, operation, first=datetime.datetime(2003, 9, 17, 20, 54, 47, 282310),
                 second=datetime.datetime(2003, 9, 17), a=None, b=None, factor=1.0):
        self.operation, self.first, self.second = operation, first, second
        self.a, self.b, self.factor = a or {}, b or {}, factor

    def line(self):
        def parts(p):
            return ",".join(f"{k}={v[0]}:{v[1]}" if k == "weekday" else f"{k}={v}" for k, v in p.items())
        return "\t".join(["delta", self.operation, datetime_field(self.first), datetime_field(self.second),
                          parts(self.a), parts(self.b), repr(self.factor)])

    def describe(self):
        return (f"{self.operation}(first={self.first}, second={self.second}, a={self.a}, b={self.b}, "
                f"factor={self.factor!r})")


def literal(node):
    """The value of a number, or of a call like date(2003, 1, 31), relativedelta(months=-1) or MO(-1)."""
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        values = [literal(argument) for argument in node.args]
        named = {keyword.arg: literal(keyword.value) for keyword in node.keywords}
        name = node.func.id
        if name in ("date", "datetime"):
            return datetime.datetime(*values)
        if name in ("relativedelta", "rdChildClass"):
            if len(values) == 2 or "dt1" in named:
                return tuple(values)
            return {key: int(value) if isinstance(value, float) and value == int(value) else value
                    for key, value in named.items()}
        return (WEEKDAY_CODES.index(name), *values)
    if isinstance(node, ast.Name):
        return (WEEKDAY_CODES.index(node.id), 1)
    return ast.literal_eval(node)


WEEKDAY_CODES = ("MO", "TU", "WE", "TH", "FR", "SA", "SU")


def delta_examples(tests):
    """Every date and every step with whole numbers in the tests, all of them with each other."""
    with open(os.path.join(tests, "test_relativedelta.py"), encoding="utf-8") as file:
        tree = ast.parse(file.read())
    dates, steps = [], []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            try:
                value = literal(node)
            except (ValueError, TypeError, IndexError):
                continue  # names of the test, and wrong types on purpose
            if isinstance(value, datetime.datetime) and value not in dates:
                dates.append(value)
            elif isinstance(value, dict) and value not in steps and not any(isinstance(v, float) for v in value.values()):
                steps.append(value)
    dates.append(datetime.datetime(2003, 9, 17, 20, 54, 47, 282310))
    for first in dates:
        yield from (DeltaCase("difference", first, second) for second in dates)
        for step in steps:
            yield DeltaCase("add", first, a=step)
            yield DeltaCase("subtract", first, a=step)
    for a in steps:
        yield from (DeltaCase(operation, a=a) for operation in ("make", "negated", "absolute"))
        yield from (DeltaCase("times", a=a, factor=factor) for factor in (28.0, 5.0, 1 / 5.0, 1 / 28, -0.5))
        for b in steps[::3]:
            yield DeltaCase("plus", a=a, b=b)
            yield DeltaCase("minus", a=a, b=b)
    for year in (1900, 2000, 2001, 2024):  # test_yearday_is_ordinal_day
        for name in ("yearday", "nlyearday"):
            yield from (DeltaCase("add", datetime.datetime(year, 1, 1), a={name: n}) for n in range(-2, 369))


def amount(r):
    kind = r.random()
    if kind < 0.75:
        return r.randint(-40, 40)
    if kind < 0.93:
        return r.randint(-10 ** r.randint(2, 7), 10 ** r.randint(2, 7))
    if kind < 0.98:
        return r.randint(-10 ** 12, 10 ** 12)
    return r.choice([2 ** 63 - 1, -2 ** 63 + 1, 10 ** 18, -10 ** 17, 999999999, -999999999, 2 ** 31])


def random_parts(r):
    parts = {}
    for name in r.sample(RELATIVE, r.choice([0, 1, 1, 2, 3, 6])):
        parts[name] = amount(r)
    for name in r.sample(sorted(ABSOLUTE), r.choice([0, 0, 0, 1, 1, 2, 4])):
        low, high = ABSOLUTE[name]
        parts[name] = r.randint(low, high) if r.random() < 0.93 else r.choice([0, -1, -5, high + 1, 40, 2 ** 31, -2 ** 40])
    if r.random() < 0.25:
        parts["weekday"] = (r.randrange(7), r.choice([1, 1, -1, 2, -2, 5, -5, 0, r.randint(-600, 600)]))
    if r.random() < 0.06:
        parts[r.choice(["yearday", "nlyearday"])] = r.choice([r.randint(1, 366), r.randint(55, 65), 0, 367, -3])
    return parts


def delta_case(r):
    operation = r.choice(OPERATIONS + ("add", "add", "add", "subtract", "difference", "difference"))
    first, second = random_datetime(r), random_datetime(r)
    if r.random() < 0.3:  # close to each other, and at month ends
        try:
            second = first + datetime.timedelta(days=r.randint(-70, 70), microseconds=r.choice([0, 1, -1, 10 ** 6]))
        except OverflowError:
            pass
    factor = r.choice([2.0, -1.0, 0.5, 1 / 3, 1 / 7, 0.0, r.uniform(-5, 5), 1e6, float(r.randint(-100, 100))])
    return DeltaCase(operation, first, second, random_parts(r), random_parts(r), factor)


MAKERS = {"parse": (parse_examples, parse_case), "iso": (iso_examples, iso_case), "delta": (delta_examples, delta_case)}


def cases(part, seed, number, size, tests):
    examples, make = MAKERS[part]
    if number == 0:
        return list(examples(tests))
    r = random.Random(f"{part} {seed} {number}")
    return [make(r) for _ in range(size)]
