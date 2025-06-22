"""
ADK supports WorkflowAgents, which provide operations for:

- SequentialAgent: The default release workflow should operate as a sequential agent.
- LoopAgent: e.g. The ReviewAgent will iterate over an entry until a quality score is met or a max iterations is reached.
- ParallelAgent: E.g. The HarvestorAgent will be capable of running in parallel to collect PR details and push them into the database.
"""
