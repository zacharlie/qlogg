"""
Media Agent

This agent is responsible for manipulating the Changelog Entries attached or
embedded media content. Many entries contain comparisons of old and new UX
or contain outdated content with an updated design embedded in the discussion.

The changelog sites are community hosted and have limited resources,
so much of the redundant content needs to be removed or replaced.

Many entries have incompatible media content, such as images that are too large,
or videos that are not in a supported format. The Media Agent will review the media
content and determine if it is suitable for the entry, and if not, it will attempt to
convert or replace the media content with a suitable alternative.

This may include clipping and slicing videos, merging and cropping images, or
selecting the most appropriate media content from a collection.

The Agent will need to resize and convert content using the provided tools.
"""
