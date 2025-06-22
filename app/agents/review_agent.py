"""
Review Agent

The default workflow is for the harvestor to collect PRs and push them into unprocessed
entries, then the review agent should automatically call the content and media agents
using a loop workflow, and after each iteration the review agent will provide an
assessment with a quality score. If the threshold is met, the entry is flagged for
approval and publication, otherwise the review agent must call the context,
content, and media agents for further enhancement.

The loop continues until either the quality threshold or max iteration conditions are met.

In addition, the review agent must accept human provided context and media content
to improve the quality of the entry, and it will also provide a summary of the entry
and its context to the content agent for further processing.
"""
