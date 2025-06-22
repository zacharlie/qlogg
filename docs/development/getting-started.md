# Getting Started with Development

This guide will get you up and running with Qlogg development in minutes.

## Prerequisites

### Required Software

- **Python 3.12+**: Download from [python.org](https://python.org)
- **Node.js 18+**: Download from [nodejs.org](https://nodejs.org)
- **Git**: Version control system
- **Task**: Task runner for automation

### Auth

You will need to create a new OAuth token at `https://github.com/settings/developers`.

On `https://github.com/settings/applications/new` configure the relevant settings:

- hosturl: `http://localhost:8080`
- callback: `http://localhost:8080/auth/callback`

Then set the `OAUTH_CLIENT_ID` and `OAUTH_CLIENT_SECRET` the `.env`
