import re
from dataclasses import dataclass
from typing import Callable
from functions import (
    greencorp_processor,
    bluesky_logistics_processor,
    eurofarb_processor,
    powergrid_processor,
    techmanufacturing_processor,
    heliosenergy_processor,
)
import json


@dataclass
class ExtractionSchema:
    year_pattern: re.Pattern
    value_pattern: re.Pattern
    converter_function: Callable


# I assumed that these reports come in the same structure each year.
# This may be totally wrong and I lost my time.
# Otherwise I would probably go some AI route to understand a context of the message?
# Probably overkill ? Coud go with some nlp libraries - 0 experience tho.
IDENTIFIERS = {
    "GreenCorp Annual Sustainability Report": ExtractionSchema(
        year_pattern=re.compile(r"Total CO2 emissions for fiscal year (\d{4})"),
        value_pattern=re.compile(r"(\d+\,\d+) metric ton"),
        converter_function=greencorp_processor,
    ),
    "BlueSky Logistics": ExtractionSchema(
        year_pattern=re.compile(r"Reporting period: Jan \d{4} - Dec (\d{4})"),
        value_pattern=re.compile(r"(\d*\.?\d+) kilotons"),
        converter_function=bluesky_logistics_processor,
    ),
    "EuroFab S.A": ExtractionSchema(
        year_pattern=re.compile(r"Rapport de Durabilité (\d{4})"),
        value_pattern=re.compile(r"(\d*\.?\d+,\d+) tonnes métriques"),
        converter_function=eurofarb_processor,
    ),
    "PowerGrid Holdings - ESG Highlights": ExtractionSchema(
        year_pattern=re.compile(r"We are proud to report that in (\d{4})"),
        value_pattern=re.compile(r"emissions stood at (\d+,\d+) tons of CO2"),
        converter_function=powergrid_processor,
    ),
    "TechManufacturing Inc.": ExtractionSchema(
        year_pattern=re.compile(r"GHG Inventory (\d{4})"),
        value_pattern=re.compile(r"Scope 1 \(direct emissions\):\s+(\d+,\d+) tCO2e"),
        converter_function=techmanufacturing_processor,
    ),
    "Helios Energy Group": ExtractionSchema(
        year_pattern=re.compile(r"Environmental KPIs \(Q4 (\d{4})\)"),
        value_pattern=re.compile(r"\|\s*([\d,]+)\s*\|\s*tCO2e"),
        converter_function=heliosenergy_processor,
    ),
}


def get_indexes(content_lines: list[str]) -> set[int]:
    """
    Parse lines contained in spippets files.
    Return starting index for each message.
    """
    indexes: set[int] = {
        idx for idx, line in enumerate(content_lines) if "snippet_" in line
    }
    return indexes


def chunk_text(content_lines: list[str], indexes: set[int]) -> list[list[str]]:
    """
    Split the snippets into seperate messages.
    My idea was that I will keep raw messages in the final file?
    But probably I'm overcomplicating it and I should simply write a for loop with regexes:)
    """
    messages = []
    for idx, line in enumerate(content_lines):
        if idx in indexes:
            new_message_lines = []
            messages.append(new_message_lines)
        new_message_lines.append(line)
    return messages


def parse_message(lines: list[str]) -> dict:
    data = dict()
    id_found = None
    for idx, line in enumerate(lines):
        # Assuming that new report/message always starts with an ID.
        if idx == 0:
            id_match: re.Match[str] = re.search(r"snippet_\d+", line)
            id_found = id_match.group().strip()
            data[id_found] = list()

    raw_message_text = "".join(lines)
    for identifier, schema in IDENTIFIERS.items():
        if identifier not in raw_message_text:
            continue

        parser: Callable = schema.converter_function
        co_value_match = re.search(schema.value_pattern, raw_message_text)
        year_match = re.search(schema.year_pattern, raw_message_text)

        if not co_value_match or not year_match:
            print(f'Matching failed for : {identifier}')
            continue

        # Call custom converter, process, coerse
        value: float = parser(
            text=raw_message_text, raw_value=co_value_match.group(1).strip()
        )
        year: str = year_match.group(1).strip()


        results = {
            "value": int(value),
            "year": int(year),
        }
        data[id_found].append(results)
    
    return data


def parse():

    parsed_data: dict = dict()
    with open("snippets.txt", "r") as file:
        content_lines: list[str] = file.readlines()

    indexes: set[int] = get_indexes(content_lines=content_lines)
    seperate_messages: list[list[str]] = chunk_text(
        content_lines=content_lines, indexes=indexes
    )

    for message in seperate_messages:
        result: dict = parse_message(lines=message)
        parsed_data.update(result)
    
    with open('result.json', 'w') as file:
        file.write(json.dumps(parsed_data, indent=2))
    


if __name__ == "__main__":
    parse()
