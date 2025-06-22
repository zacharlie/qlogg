"""
Pull Request entries

The Pull Request object is used to represent a pull request in the system, which
may optionally be harvested as a changelog entry.

It is used to store metadata about the pull request, such as its number, title, body,
labels, and other related information.

It is also used to harvest and attach additional information from the pull request discussion,
such as comments, reactions, and other related data.

The Pull Request object is used to identify relationships between pull requests and issues
for changelog entry context, as well as to identify relationships between pull requests,
such as duplicates, related pull requests, and other metadata for the triage agent and recommendation engine.
"""
