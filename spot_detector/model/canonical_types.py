import unicodedata
from math import isfinite
from typing import Annotated

from pydantic import AfterValidator

# bump SCHEMA_VERSION in config_fingerprint.py
# if SIGNIFICANT_DIGITS needs to change
SIGNIFICANT_DIGITS = 6

type JSONValue = None | bool | int | float | str | list["JSONValue"] | dict[str, "JSONValue"]


def quantize_float(value: float) -> float:
    """Reduce a float to `SIGNIFICANT_DIGITS` significant digits.

    Turns -0.0 into 0.0 and raises ValueError on non-finite values.
    """
    number = value + 0.0
    if not isfinite(number):
        raise ValueError("non-finite value in configuration")
    return float(f"{number:.{SIGNIFICANT_DIGITS - 1}e}")


CanonicalFloat = Annotated[float, AfterValidator(quantize_float)]
"""Annotation to put on the float fields of the models.

Quantizes at setting time. Enable `validate_assignment` on the models using it,
otherwise validation on setting after construction will be bypassed.
"""


def canonical_repr(value: object) -> JSONValue:
    """Recursively normalize a structure before serialization."""
    if value is None or isinstance(value, bool):
        return value

    if isinstance(value, int):
        return value

    if isinstance(value, float):
        return quantize_float(value)

    if isinstance(value, str):
        return unicodedata.normalize("NFC", value)

    if isinstance(value, (list, tuple)):
        return [canonical_repr(item) for item in value]  # pyright: ignore[reportUnknownVariableType, reportUnknownArgumentType]

    if isinstance(value, dict):
        return {
            unicodedata.normalize("NFC", str(key)): canonical_repr(item)  # pyright: ignore[reportUnknownArgumentType]
            for key, item in value.items()  # pyright: ignore[reportUnknownVariableType]
        }
    raise TypeError(f"unserializable type in the canonical view: {type(value)!r}")
