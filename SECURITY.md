# Security policy

## Reporting a vulnerability

Please report security issues privately through GitHub: **Security → Report a vulnerability** on this repository. If that button is not available, open an issue that only says you have a security report and asks for a private channel; do not include details. Do not disclose the issue publicly.

You can expect a first reply within 7 days. Include the affected file, what an attacker could do, and steps to reproduce.

## Scope

ReelDNA ships shell hooks that run on your machine inside your AI agent, plus a `SKILL.md` that tells the agent to download media and call external APIs. Relevant reports include:

- A hook that can be made to run unintended commands or write outside the project.
- Instructions in `SKILL.md` that lead the agent to leak secrets (`FISH_AUDIO_API_KEY`, `PIXABAY_API_KEY`, OAuth tokens) or to spend credits without telling the user.

ReelDNA never stores credentials. API keys are read from environment variables you set yourself; never commit them.
