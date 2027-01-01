import re

from .base import PatternDetector

_D = [[(i + j) % 5 + (5 if (i >= 5) != (j >= 5) else 0) if i < 5 else
       ((i - j) % 5 + (5 if j < 5 else 0)) for j in range(10)] for i in range(10)]
_P = [list(range(10)), [1, 5, 7, 6, 2, 8, 3, 0, 9, 4]]
for _ in range(6):
    _P.append([_P[1][x] for x in _P[-1]])


def verhoeff_ok(number: str) -> bool:
    check = 0
    for i, digit in enumerate(reversed(number)):
        check = _D[check][_P[i % 8][int(digit)]]
    return check == 0


class AadhaarDetector(PatternDetector):
    type = "AADHAAR"
    # 12 digits, solid or 4-4-4 with one consistent separator; never part of a longer number.
    pattern = re.compile(r"(?<![0-9+])(?<!\d[ .-])\d{4}([ .-]?)\d{4}\1\d{4}(?![0-9])(?![ .-]\d)",
                         re.ASCII)

    def validate(self, value):
        number = re.sub(r"\D", "", value)
        if number[0] in "01":  # never issued; kept because mistyped or test data is still sensitive
            return "format_only"
        return "valid" if verhoeff_ok(number) else "checksum_failed"

    def shape(self, value):
        return "grouped" if re.search(r"\D", value) else "solid"
