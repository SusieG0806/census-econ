census-econ
===========

``census-econ`` is a user-friendly Python client for the
U.S. Census Bureau Economic Indicators Time Series API.

The package provides convenient access to Census economic data
while converting code-oriented API output into readable,
analysis-ready pandas DataFrames.

Key Features
------------

* Convenient access to Census Economic Indicators datasets
* Readable labels alongside original Census codes
* Numeric and date parsing
* Boolean conversion for Census yes/no fields
* Dataset-specific convenience functions
* Retry and error handling
* Tidy pandas DataFrame output

Currently Supported Datasets
----------------------------

* New Residential Construction (``resconst``)
* Advance Monthly Retail Sales (``marts``)
* Business Formation Statistics (``bfs``)

Contents
--------

.. toctree::
   :maxdepth: 2
   :caption: Documentation

   installation
   usage
   api