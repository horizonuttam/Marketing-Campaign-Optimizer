"""Public Campaign Optimization package

Expose the main optimisation function and data loader.
"""
from .model import optimize_media_selection
from .data import load_media_data

__all__ = ["optimize_media_selection", "load_media_data"]
