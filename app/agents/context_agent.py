"""
Context Agent

This agent is responsible for reviewing the changelog entry context and its relations
to different elements in the ecosystem, such as issues, QEPs, related historic entries,
and other information relevant to a particular entry.

It will retrieve the context for the entry (using RAG) and determine how much context
is available or required. For detailed entries with straightforward functionality,
little additional context may be required (possibly requesting new content from the harvestor).

For more complex entries, such as complex code changes or PRs with significant review
discussion and refactoring, the agent will need to determine what additional context is
required and retrieve it.

The Context agent will review and provide a summary of context to the content agent.
"""
