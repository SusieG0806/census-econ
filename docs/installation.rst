Installation
============

Installing census-econ
----------------------

Once published, ``census-econ`` can be installed with:

.. code-block:: bash

   pip install census-econ

For local development, clone the repository and use ``uv``:

.. code-block:: bash

   git clone <repository-url>
   cd census-econ
   uv sync

API Key
-------

A U.S. Census Bureau API key is required to make API requests.

Store the key in the ``CENSUS_API_KEY`` environment variable:

.. code-block:: bash

   export CENSUS_API_KEY="your-api-key"

Do not commit API keys or other secrets to GitHub.

You can then create a client without including the key in your code:

.. code-block:: python

   from census_econ import CensusEconClient

   client = CensusEconClient()

You may also provide a key explicitly:

.. code-block:: python

   from census_econ import CensusEconClient

   client = CensusEconClient(
       api_key="your-api-key"
   )

Using an environment variable is recommended.