"""Why a build can fail. The class name is what the command prints."""


class BuildError(Exception):
    """A build that must stop without writing a Bundle."""


class FetchFailed(BuildError):
    """git could not get the commit from the source."""


class LicenseNotAllowed(BuildError):
    """The upstream license is missing or is not on the allowlist."""


class TooManyFiles(BuildError):
    """The Snapshot has more files than the web app may load."""


class BundleTooLarge(BuildError):
    """The Bundle is bigger than the web app may load."""
