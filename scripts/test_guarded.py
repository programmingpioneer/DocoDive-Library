"""Run the Flask fixture suite without application startup or network access."""

from importlib.abc import MetaPathFinder
import os
from pathlib import Path
import sys
import unittest


class NoLiveApp(MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname == "app":
            raise RuntimeError("The fixture suite cannot import the live Flask app.")


def no_network(event, args):
    if event in {"socket.connect", "socket.getaddrinfo", "socket.gethostbyname", "socket.sendto"}:
        raise RuntimeError("The fixture suite cannot connect to the network.")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    sys.path[:0] = [str(root), str(root / "tests")]
    os.environ.update(PYTHON_DOTENV_DISABLED="1", AWS_EC2_METADATA_DISABLED="true")
    sys.meta_path.insert(0, NoLiveApp())
    sys.addaudithook(no_network)
    suite = unittest.defaultTestLoader.discover(str(root / "tests"))
    raise SystemExit(not unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful())
