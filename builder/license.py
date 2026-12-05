"""Decide whether a Snapshot's license is one we may ship.

The check fails closed. The whole text has to match a license on the allowlist, so that
a rider, an extra clause or an edited word is refused and not mistaken for the original.
Layout, list markers, quotes and commas are ignored; copyright holders may be named.
"""

import hashlib
import re

from .errors import LicenseNotAllowed

MIT_TERMS = (
    "permission is hereby granted free of charge to any person obtaining a copy of this "
    "software and associated documentation files (the software) to deal in the software "
    "without restriction including without limitation the rights to use copy modify merge "
    "publish distribute sublicense and/or sell copies of the software and to permit persons "
    "to whom the software is furnished to do so subject to the following conditions: the "
    "above copyright notice and this permission notice shall be included in all copies or "
    "substantial portions of the software. the software is provided as is without warranty "
    "of any kind express or implied including but not limited to the warranties of "
    "merchantability fitness for a particular purpose and noninfringement. in no event "
    "shall the authors or copyright holders be liable for any claim damages or other "
    "liability whether in an action of contract tort or otherwise arising from out of or "
    "in connection with the software or the use or other dealings in the software."
)

# `{who}` marks the places where a BSD text names the holder.
BSD_CONDITIONS = (
    "redistribution and use in source and binary forms with or without modification are "
    "permitted provided that the following conditions are met: redistributions of source "
    "code must retain the above copyright notice this list of conditions and the following "
    "disclaimer. redistributions in binary form must reproduce the above copyright notice "
    "this list of conditions and the following disclaimer in the documentation and/or "
    "other materials provided with the distribution."
)
BSD_NO_ENDORSEMENT = (
    "neither the name of {who} may be used to endorse or promote products derived from "
    "this software without specific prior written permission."
)
BSD_DISCLAIMER = (
    "this software is provided by {who} as is and any express or implied warranties "
    "including but not limited to the implied warranties of merchantability and fitness "
    "for a particular purpose are disclaimed. in no event shall {who} be liable for any "
    "direct indirect incidental special exemplary or consequential damages (including but "
    "not limited to procurement of substitute goods or services; loss of use data or "
    "profits; or business interruption) however caused and on any theory of liability "
    "whether in contract strict liability or tort (including negligence or otherwise) "
    "arising in any way out of the use of this software even if advised of the possibility "
    "of such damage."
)

# SHA-256 of the normalized text of https://www.apache.org/licenses/LICENSE-2.0.txt:
# the terms, and the optional appendix without its copyright line.
APACHE_TERMS_SHA256 = "6c9f46740c8e43080fff715f2ad51e37202492c7fda5ae2428e21ff4edf9f5a2"
APACHE_APPENDIX_SHA256 = "ee0a9930173e0bb743b4636ded7b037b0537f34074f5637d336e7dd0c182efd0"
APACHE_TERMS_END = "end of terms and conditions"
# A dated notice, or the appendix's placeholder for one. Projects fill in their own.
COPYRIGHT_NOTICE = re.compile(r"Copyright (\(c\) |© )?(\d{4}|\[yyyy\])")

# Lines that may stand above the grant: titles, copyright notices and rules.
HEADER_LINE = re.compile(
    r"(the )?(mit|isc|bsd|apache)\b.{0,40}licen[cs]e( \((mit|bsd)\))?"
    r"|licen[cs]e|apache license|version 2\.0 january 2004|https?://www\.apache\.org/licenses/"
    r"|(copyright|\(c\)|©).*|all rights reserved\.?|[=-]*"
)


def identify(text: str) -> str:
    """The SPDX id of an allowed license, or raise `LicenseNotAllowed`."""
    lines = [line.strip().lstrip("#").strip() for line in text.splitlines()]
    while lines and HEADER_LINE.fullmatch(_normalize(lines[0])):
        del lines[0]
    body = _normalize("\n".join(lines))

    if body == MIT_TERMS:
        return "MIT"
    if _matches(f"{BSD_CONDITIONS} {BSD_DISCLAIMER}", body):
        return "BSD-2-Clause"
    if _matches(f"{BSD_CONDITIONS} {BSD_NO_ENDORSEMENT} {BSD_DISCLAIMER}", body):
        return "BSD-3-Clause"
    if _is_apache(lines):
        return "Apache-2.0"
    raise LicenseNotAllowed("the license text is not MIT, BSD-2-Clause, BSD-3-Clause or Apache-2.0")


def _normalize(text: str) -> str:
    unmarked = re.sub(r"(?m)^\s*(\d\.|\*|-|•)\s+", "", text)
    unpunctuated = re.sub("[\"',“”‘’]", "", unmarked)  # noqa: RUF001 (curly quotes)
    return " ".join(unpunctuated.split()).lower()


def _matches(template: str, body: str) -> bool:
    pattern = r".{1,100}?".join(re.escape(part) for part in template.split("{who}"))
    return re.fullmatch(pattern, body) is not None


def _is_apache(lines: list[str]) -> bool:
    body = _normalize("\n".join(line for line in lines if not COPYRIGHT_NOTICE.match(line)))
    terms, _, appendix = body.partition(APACHE_TERMS_END)
    if _sha256(terms.strip()) != APACHE_TERMS_SHA256:
        return False
    return not appendix or _sha256(appendix.strip()) == APACHE_APPENDIX_SHA256


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()
