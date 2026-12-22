"""Run the REST API: python -m k_commerce_normalizer.serve"""
import os

import uvicorn


def main() -> None:
    uvicorn.run("k_commerce_normalizer.api:app", host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))


if __name__ == "__main__":
    main()
