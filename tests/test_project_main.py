from packaging.version import Version

import backlog


def test_version_format() -> None:
    parsed: Version = Version(version=backlog.__version__)
    assert len(parsed.release) == 3
    assert not parsed.is_prerelease
    assert not parsed.is_devrelease
