"""
Review Agent

The default workflow is for the harvestor to collect PRs and push them into unprocessed
entries, then the review agent should automatically call the context agent and media agents
to update the entry content. After each iteration of changes, the review agent should calculate a
quality score for the entry, and if it meets the threshold, it should mark the entry as ready for review.

Otherwise the review should continue with "additional context required" or "unsuitable media" operations.
"""
