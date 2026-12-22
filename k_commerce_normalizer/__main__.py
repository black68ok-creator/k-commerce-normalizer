"""CLI: python -m k_commerce_normalizer "title" [price]   |   echo titles | python -m k_commerce_normalizer --batch"""
import json
import sys

from .engine import normalize, normalize_batch


def main() -> None:
    args = sys.argv[1:]
    if args and args[0] == "--batch":
        lines = [l.strip() for l in sys.stdin if l.strip()]
        print(json.dumps(normalize_batch(lines), ensure_ascii=False, indent=2))
        return
    if not args:
        print(__doc__)
        return
    price = args[1] if len(args) > 1 else None
    print(json.dumps(normalize(args[0], price), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
