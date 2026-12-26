
import csv

from pathlib import Path


def parse_csv_log(
    file_path: str | Path
) -> list[dict[str, str | None]]:
    """
    Read a CSV security log and convert its rows into dictionaries.

    Returns a list of dictionaries.

    This function handles CSV reading only.
    Data validation and normalization will be handled separately.
    """

    # Convert the provided path into a Path object
    path = Path(file_path)

    # Check whether the file exists
    if not path.exists():

        raise FileNotFoundError(
            f"Log file not found: {path}"
        )

    # Check whether the path points to a file
    if not path.is_file():

        raise ValueError(
            f"The provided path is not a file: {path}"
        )

    try:

        # Open the CSV file safely
        with path.open(
            mode="r",
            encoding="utf-8-sig",
            newline=""
        ) as csv_file:

            # Read CSV records using column headers
            reader = csv.DictReader(
                csv_file,
                strict=True
            )

            # Check whether a header row exists
            if reader.fieldnames is None:

                raise ValueError(
                    "CSV file is empty or missing its header row."
                )

            records = []

            # Read each CSV row
            for row in reader:

                # Detect rows containing more values than headers
                if None in row:

                    raise ValueError(
                        "CSV row ending at line "
                        f"{reader.line_num} contains more values "
                        "than the available headers."
                    )

                records.append(row)

            return records

    except UnicodeDecodeError as error:

        raise ValueError(
            "Unable to read CSV file. Expected UTF-8 encoding."
        ) from error

    except csv.Error as error:

        raise ValueError(
            f"Unable to parse CSV file: {error}"
        ) from error
