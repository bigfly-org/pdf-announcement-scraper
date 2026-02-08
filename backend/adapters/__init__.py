"""Adapters package - registers all data source adapters."""

from backend.adapters.factory import AdapterFactory
from backend.adapters.listing import ListingAdapter
from backend.adapters.refinancing import RefinancingAdapter

# Register available adapters
AdapterFactory.register("listing", ListingAdapter)
AdapterFactory.register("refinancing", RefinancingAdapter)
