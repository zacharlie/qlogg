"""
The clients entity should provide singleton instances of various clients, such as REST API clients
for integration services (github, qgis_web, qgis_changelog, etc.) and other services that
are used throughout the application. This allows for easy access to these clients via the `app.state.client_id` instance
and ensures that we can enforce rate limiting and other constraints on these clients globally regardless of the calling operation.

This pattern is not just restricted to rest clients, but can also be used for other services such as agent and tool requests.
"""
