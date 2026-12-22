"""K-Commerce Product Name Normalizer engine."""
from .engine import MAX_BATCH_SIZE, compare_unit_prices, normalize, normalize_batch

__version__ = "0.1.0"
__all__ = ["normalize", "normalize_batch", "compare_unit_prices", "MAX_BATCH_SIZE", "__version__"]
