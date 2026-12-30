class DownloaderError(Exception):
    """An expected error that can be presented to the operator."""


class ConfigurationError(DownloaderError):
    """The local settings file is invalid."""
