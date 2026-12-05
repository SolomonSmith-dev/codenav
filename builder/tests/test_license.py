"""The license check, driven through the command: what ships, what fails the build."""

from pathlib import Path

import pytest

from .conftest import BSD_3_CLAUSE, Build, Upstream

APACHE_2_0 = (Path(__file__).parent / "fixtures" / "Apache-2.0.txt").read_text()

MIT = """\
The MIT License (MIT)

Copyright (c) 2018 Example Author

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
"""

BSD_2_CLAUSE = (
    BSD_3_CLAUSE[: BSD_3_CLAUSE.index("3.  Neither")]
    + (BSD_3_CLAUSE[BSD_3_CLAUSE.index("THIS SOFTWARE IS PROVIDED") :])
)

# The same terms as Markdown with bullets, a linked holder and a named third clause.
BSD_3_MARKDOWN = (
    BSD_3_CLAUSE.replace(
        "Copyright 2010 Example Authors",
        "Copyright © 2019, [Example Ltd](https://example.invalid/).\nAll rights reserved.",
    )
    .replace("1.  ", "* ")
    .replace("2.  ", "* ")
    .replace("3.  ", "* ")
    .replace("the copyright holder nor the names of its\n", "Example nor the names of its\n")
)

ADVERTISING_CLAUSE = """\
4.  All advertising materials mentioning features or use of this software
    must display an acknowledgement.

THIS SOFTWARE IS PROVIDED"""

# Riders written so that they sit where a license lets free text stand.
DATED_RIDER = "Copyright 2024 Example. Commercial use is prohibited.\n"
UNDATED_RIDER = "Copyright holders forbid all commercial use.\n"

BSD_3_TITLED = 'BSD 3-Clause "New" or "Revised" License\n\n' + BSD_3_CLAUSE.replace(
    "Copyright 2010 Example Authors",
    "Copyright (c) 2015-present, Example, Inc.\nCopyright (c) Another Holder\nAll rights reserved.",
)


@pytest.mark.parametrize(
    ("name", "text", "spdx"),
    [
        ("LICENSE", MIT, "MIT"),
        ("LICENSE", BSD_2_CLAUSE, "BSD-2-Clause"),
        ("LICENSE.txt", BSD_3_CLAUSE, "BSD-3-Clause"),
        ("LICENSE.md", BSD_3_MARKDOWN, "BSD-3-Clause"),
        ("LICENSE", BSD_3_TITLED, "BSD-3-Clause"),
        ("COPYING", APACHE_2_0, "Apache-2.0"),
        ("LICENSE", APACHE_2_0.split("   APPENDIX:")[0], "Apache-2.0"),
        # Some upstream copies stop at the last word of section 9.
        ("LICENSE", APACHE_2_0.split("   END OF TERMS")[0], "Apache-2.0"),
        (
            "LICENSE",
            APACHE_2_0.replace("[yyyy] [name of copyright owner]", "2020 Me"),
            "Apache-2.0",
        ),
    ],
)
def test_allowed_licenses_are_recorded(
    upstream: Upstream, build: Build, name: str, text: str, spdx: str
) -> None:
    sha = upstream.commit({name: text, "app.py": "pass\n"})

    result = build.snapshot(sha)

    assert result.exit_code == 0, result.output
    assert build.meta()["license_spdx"] == spdx
    assert (build.bundle() / "LICENSE").read_text() == text


@pytest.mark.parametrize(
    "files",
    [
        pytest.param({}, id="no license file"),
        pytest.param({"LICENSE": "GNU GENERAL PUBLIC LICENSE\nVersion 3\n"}, id="GPL"),
        pytest.param({"LICENSE": MIT + "\nCommons Clause: you may not sell it.\n"}, id="rider"),
        pytest.param(
            {"LICENSE": MIT.replace("Permission is", "Not for commercial use.\n\nPermission is")},
            id="rider above the grant",
        ),
        pytest.param(
            {"LICENSE": MIT.replace("without restriction", "for research only")}, id="edited MIT"
        ),
        pytest.param(
            {"LICENSE": BSD_3_CLAUSE.replace("THIS SOFTWARE IS PROVIDED", ADVERTISING_CLAUSE)},
            id="BSD 4 clause",
        ),
        pytest.param(
            {"LICENSE": APACHE_2_0.replace("royalty-free", "fee-bearing")}, id="edited Apache"
        ),
        pytest.param({"LICENSE": APACHE_2_0 + "\nNo military use.\n"}, id="Apache rider"),
        pytest.param(
            {"LICENSE": APACHE_2_0 + "\nCopyright holders forbid military use.\n"},
            id="rider that starts like a notice",
        ),
        pytest.param(
            {"LICENSE": APACHE_2_0.split("   APPENDIX:")[0].rstrip() + " No military use.\n"},
            id="rider on the last line of the terms",
        ),
        pytest.param({"LICENSE": UNDATED_RIDER + MIT}, id="undated rider as a notice"),
        pytest.param({"LICENSE": DATED_RIDER + MIT}, id="dated rider as a notice"),
        pytest.param({"LICENSE": "MIT non-commercial license\n\n" + MIT}, id="rider as a title"),
        pytest.param({"LICENSE": APACHE_2_0 + DATED_RIDER}, id="dated rider after Apache"),
        pytest.param(
            {"LICENSE": APACHE_2_0.replace("   2. Grant", DATED_RIDER + "\n   2. Grant")},
            id="dated rider inside the Apache terms",
        ),
        pytest.param(
            {
                "LICENSE": BSD_3_CLAUSE.replace(
                    "THE COPYRIGHT HOLDERS AND CONTRIBUTORS\n",
                    "US. COMMERCIAL USE IS FORBIDDEN\n",
                )
            },
            id="rider as the BSD holder",
        ),
        pytest.param({"LICENSE": MIT, "COPYING": "GNU GENERAL PUBLIC LICENSE\n"}, id="two files"),
        pytest.param({"LICENSE": b"\xff\xfe\x00"}, id="not text"),
    ],
)
def test_any_other_license_fails_the_build(
    upstream: Upstream, build: Build, files: dict[str, str | bytes]
) -> None:
    sha = upstream.commit(files | {"app.py": "pass\n"})

    result = build.snapshot(sha)

    assert result.exit_code == 1
    assert "LicenseNotAllowed" in result.output
    assert not build.bundle().exists()


@pytest.mark.parametrize("name", ["license.py", "license_utils.py", "license-tools/run.py"])
def test_a_source_file_named_like_a_license_is_not_a_license_file(
    upstream: Upstream, build: Build, name: str
) -> None:
    sha = upstream.commit({"LICENSE": MIT, name: "KEY = None\n"})

    result = build.snapshot(sha)

    assert result.exit_code == 0, result.output
    assert build.meta()["license_spdx"] == "MIT"
