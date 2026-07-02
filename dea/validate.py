"""DEA registration number checksum validation and test-number generation.

Format: 2 letters + 7 digits, e.g. "AB1234563"
  - 1st letter: registrant type
  - 2nd letter: first letter of registrant's (or business's) last name
  - digits 1-6: registrant-specific number
  - digit 7: check digit

Check digit algorithm:
  sum_odd  = digit1 + digit3 + digit5
  sum_even = (digit2 + digit4 + digit6) * 2
  check    = (sum_odd + sum_even) % 10
"""

import random
import re

REGISTRANT_TYPES = {
    "A": "Dispenser (Hospitals, Pharmacies, Practitioners) - original series",
    "B": "Dispenser (Hospitals, Pharmacies, Practitioners)",
    "C": "Practitioner",
    "F": "Dispenser (Hospitals, Pharmacies, Practitioners)",
    "G": "Practitioner (Government agency)",
    "M": "Mid-Level Practitioner (Nurse Practitioner, Physician Assistant, Optometrist, etc.)",
    "P": "Distributor, Researcher, Analytical Lab, Importer, Exporter, or Reverse Distributor",
    "R": "Distributor, Researcher, Analytical Lab, Importer, Exporter, or Reverse Distributor",
    "X": "Narcotic Treatment Program / Buprenorphine-waivered Practitioner",
    "9": "Non-registrant (internal use / test number)",
}

_FORMAT_RE = re.compile(r"^[A-Z9]{2}\d{7}$")


def _check_digit(first_six_digits: str) -> int:
    d = first_six_digits
    sum_odd = int(d[0]) + int(d[2]) + int(d[4])
    sum_even = (int(d[1]) + int(d[3]) + int(d[5])) * 2
    return (sum_odd + sum_even) % 10


def validate(dea: str) -> dict:
    cleaned = dea.strip().upper()

    if not _FORMAT_RE.match(cleaned):
        return {
            "dea": cleaned,
            "valid": False,
            "reason": "Must be 2 letters followed by 7 digits (e.g. AB1234563)",
        }

    letter1, letter2 = cleaned[0], cleaned[1]
    digits = cleaned[2:]
    expected = _check_digit(digits[:6])
    actual = int(digits[6])

    if letter1 not in REGISTRANT_TYPES:
        return {
            "dea": cleaned,
            "valid": False,
            "reason": f"Unrecognized registrant type letter: {letter1}",
        }

    if expected != actual:
        return {
            "dea": cleaned,
            "valid": False,
            "reason": f"Checksum mismatch: expected check digit {expected}, got {actual}",
        }

    return {
        "dea": cleaned,
        "valid": True,
        "registrantType": REGISTRANT_TYPES[letter1],
        "registrantLastNameInitial": letter2,
    }


def generate_test(last_name: str) -> dict:
    if not last_name or not last_name.strip():
        raise ValueError("lastName is required")

    letter1 = "A"
    letter2 = last_name.strip()[0].upper()
    first_six = "".join(str(random.randint(0, 9)) for _ in range(6))
    check = _check_digit(first_six)
    number = f"{letter1}{letter2}{first_six}{check}"

    return {
        "dea": number,
        "disclaimer": (
            "This is a randomly generated test DEA number for development and "
            "testing purposes only. It is not a real DEA registration."
        ),
        "registrantType": REGISTRANT_TYPES[letter1],
    }
