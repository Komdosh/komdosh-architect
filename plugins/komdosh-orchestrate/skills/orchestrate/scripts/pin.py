"""Keep this task's standalone helpers usable across marketplace upgrades."""
import argparse
from pathlib import Path


def pin(target):
    if not target.is_absolute() or target.is_symlink():
        raise ValueError("Use an absolute, private task directory outside the plugin cache.")
    source = Path(__file__).resolve().parent
    files = {name: (source / name).read_bytes() for name in ("todo.py", "session_claims.py", "dispatch.py")}
    if target.exists():
        if set(target.iterdir()) != {target / name for name in files}:
            raise ValueError("Unexpected files or incomplete pin. Use a fresh directory.")
        for name, body in files.items():
            path = target / name
            if path.is_symlink() or not path.is_file() or path.read_bytes() != body:
                raise ValueError("Different helper version or local edits. Reconcile before switching.")
    else:
        target.mkdir(mode=0o700)
        for name, body in files.items():
            with (target / name).open("xb") as out:
                out.write(body)
    print(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    try:
        pin(parser.parse_args().target)
    except (OSError, ValueError) as error:
        parser.error(str(error))
