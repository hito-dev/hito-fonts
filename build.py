"""Build all families in dependency order; optionally validate and render proofs."""
from pathlib import Path
import argparse
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--validate', action='store_true')
    parser.add_argument('--proofs', action='store_true')
    args = parser.parse_args()
    families = [
        ('hito-sans', 'build_hito.py', 'validate_hito.py', 'render_hito.py'),
        ('hito-mono', 'build.py', 'validate.py', 'render.py'),
        ('hito-address-mono', 'build.py', 'validate.py', 'render.py'),
    ]
    for directory, build, validate, render in families:
        for script in [build] + ([validate] if args.validate else []) + ([render] if args.proofs else []):
            subprocess.run([sys.executable, str(ROOT / directory / script)], check=True)


if __name__ == '__main__':
    main()
