import re


def powergrid_processor(text: str, raw_value: str) -> float:
    raw_value = raw_value.replace(",", "")

    how_match: re.Match[str] | None = re.search(r"in \d{4} we (\w+) our Scope 1", text)
    by_match: re.Match[str] | None = re.search(r"emissions by (\d+)% compared", text)

    if not how_match or not by_match:
        return float(raw_value)

    value = float(raw_value) * ( int(by_match.group(1)) / 100 )
    how = how_match.group(1)
    if how == "increased":
        return float(raw_value) + value
    if how == "reduced":
        return float(raw_value) - value


def greencorp_processor(text: str, raw_value: str) -> float:
    return float(raw_value.replace(",", ""))


def bluesky_logistics_processor(text: str, raw_value: str) -> float:
    return float(raw_value) * 1000


def eurofarb_processor(text: str, raw_value: str) -> float:
    return float(raw_value.replace(".", "").replace(",", "."))


def techmanufacturing_processor(text: str, raw_value: str) -> float:
    return float(raw_value.replace(",", ""))


def heliosenergy_processor(text: str, raw_value: str) -> float:
    return float(raw_value.replace(",", ""))
