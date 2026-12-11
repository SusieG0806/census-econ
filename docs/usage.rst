Usage
=====

Creating a Client
-----------------

Start by importing and creating a client:

.. code-block:: python

   from census_econ import CensusEconClient

   client = CensusEconClient()

Residential Construction
------------------------

Retrieve New Residential Construction data:

.. code-block:: python

   housing = client.get_residential_construction(
       time_period="2025-01"
   )

   print(housing.head())

The cleaned output includes columns such as:

* ``value``
* ``data_type``
* ``data_type_label``
* ``category``
* ``category_label``
* ``seasonally_adjusted``
* ``is_error``
* ``date``

For example, a raw Census code such as:

.. code-block:: text

   ASTARTS

is supplemented with a readable label:

.. code-block:: text

   Annualized housing starts

Retail Sales
------------

Retrieve Advance Monthly Retail Sales data:

.. code-block:: python

   retail = client.get_retail_sales(
       time_period="2025-01"
   )

   print(retail.head())

For example, the Census category code:

.. code-block:: text

   444

is supplemented with:

.. code-block:: text

   Building material and garden equipment and supplies dealers

Data-type codes are also labeled. For example:

.. code-block:: text

   MPCSM

becomes:

.. code-block:: text

   Month-to-month percent change in sales

Business Formation Statistics
-----------------------------

Retrieve Business Formation Statistics:

.. code-block:: python

   bfs = client.get_business_formations(
       time_period="2025-01"
   )

   print(bfs.head())

The default geography is the United States.

For example:

.. code-block:: text

   BA_HBA

is supplemented with:

.. code-block:: text

   High-Propensity Business Applications

Raw Data
--------

Convenience functions return cleaned data by default.

To request the original Census API output, set ``clean=False``:

.. code-block:: python

   raw = client.get_residential_construction(
       time_period="2025-01",
       clean=False,
   )

Generic Queries
---------------

The general ``get`` method can also be used directly:

.. code-block:: python

   df = client.get(
       dataset="resconst",
       variables=[
           "cell_value",
           "data_type_code",
           "category_code",
           "seasonally_adj",
           "error_data",
       ],
       time_period="2025-01",
   )

Datasets requiring a geography predicate can use the
``geography`` argument:

.. code-block:: python

   df = client.get(
       dataset="bfs",
       variables=[
           "cell_value",
           "data_type_code",
           "category_code",
           "seasonally_adj",
       ],
       time_period="2025-01",
       geography="us:*",
   )

Error Handling
--------------

``census-econ`` provides the ``CensusEconError`` exception:

.. code-block:: python

   from census_econ import CensusEconClient, CensusEconError

   try:
       client = CensusEconClient()
       df = client.get_retail_sales(
           time_period="2025-01"
       )
   except CensusEconError as exc:
       print(exc)

The client provides handling for missing API keys, timeouts,
rate limits, temporary server errors, HTTP request failures,
and non-JSON responses.