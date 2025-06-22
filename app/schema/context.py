"""
The context object is a data dump and relational object that provides contextual information about entries.

It must be capable of storing a wide range of information, including:
- Scraped web content (e.g. from the QGIS Changelog website)
- Related entries (e.g. other entries that are similar or related)
- Similar historic changes (e.g. previous changes that are similar)
- QEP details (e.g. related QEPs, their status, and other metadata)
- Related issues (e.g. issues that are related to the entry)
- Other metadata (e.g. tags, categories, etc.)

The context object should be flexible enough to accommodate various types of information and relationships.
"""
