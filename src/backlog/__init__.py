from importlib.metadata import version

__version__ = version("backlog")


def main() -> None:
    print(f"backlog {__version__}")
