# BugLens AI

**Hack The New Year 2027 · Works on My Machine**

A maintainer opens an issue, compares it with earlier reports and edits a follow-up before replying. BugLens never writes to GitHub or runs a contributor’s code.

## Try it in two minutes

Python 3.9+ and Git are enough. No pip packages, Node build or database required.

    git clone https://github.com/Rishivardhan369/BugLens-AI.git
    cd BugLens-AI
    python -m unittest -v
    python buglens.py

Your browser opens on a local address. Keep the terminal open. Press Ctrl+C to stop. If you already have the repo, start from the test command.

Select **Saved review** in the left column to explore a shortened reconstruction of the 31 December test. This needs no credentials. For a fresh review, click **Load VS Code #353796**, check that the issue was imported, choose the analysis mode and click **Analyse issue**. Ctrl+Enter also runs analysis. Switch to **Evidence** for the full comparison and **Reply** to edit and copy the draft. Export before switching reports. Recent reviews retain only the original drafts in this tab.

## Why a matching message matters

In our test, [VS Code #353796](https://github.com/microsoft/vscode/issues/353796) and [#353668](https://github.com/microsoft/vscode/issues/353668) had 21% title overlap but shared the message “This connection is read-only”. One question for the maintainer is whether the client and remote host changed versions together. An identical message alone cannot establish a common cause.

GitHub returned the related report. Tavily returned five web results. None passed the evidence filter in that run. The review keeps weak matches separate so the maintainer can inspect rejected results. Search results may change.

## How the modes work

| Mode | Retrieval | Draft |
|---|---|---|
| Local demo | Fictional examples or manual text | Python rules |
| GitHub | Public issue search | Python rules |
| Tavily + local rules | Web search plus GitHub when a repository is supplied | Python rules |
| Nebius + Tavily | Same retrieval, followed by Nebius Token Factory chat inference | Model response with local fallback on failure |

The browser talks to a local Python HTTP server. Import and Load contact GitHub even when the demo is selected. The issue queue excludes pull requests from up to 30 recently updated items. Searches prioritise a recognised quoted symptom before trying error names or title terms. The service removes self-links and repeated URLs, then ranks excerpts by message matches, shared errors and title overlap. Title overlap uses the size of the shared word set divided by the combined set after filtering.

For recognised quoted symptoms, the shortlist keeps matches with the phrase, a shared error name or at least 45% title overlap. Up to six sources reach review. The Tavily panel explains excluded links. In local mode, the title can trigger a regression suggestion independently of the links. Maintainers decide whether the evidence supports it.

## Provider setup

Create a private .env beside buglens.py. Keep existing entries and add only the values you have. Restart after edits. Never commit or share this file.

| Variable | Purpose |
|---|---|
| BUGLENS_GITHUB_TOKEN | Optional read-only access to public resources. The app caches responses for two minutes and respects rate limit cooldowns. |
| TAVILY_API_KEY | Enables Tavily Search. Sends the public title or extracted phrase and repository. |
| NEBIUS_API_KEY | Enables inference with Tavily in the combined mode. |
| NEBIUS_MODEL | Choose a supported chat model in your Nebius account. |

Check Connections for key presence and the Triage panel for request success. Live requests can use provider credits. Use public, non-sensitive reports only. Automatic redaction is incomplete.

### Nebius implementation

The server passes the reviewed issue and selected excerpts as untrusted data to the chat model. It requests a classification, reasoning, numbered references, follow-up questions and a draft reply. Python checks the result structure, allowed labels and citation ranges. If inference fails, the app shows the error and labels the local fallback. Valid source numbers do not guarantee correct reasoning.

GitHub and Tavily were tested live. Nebius account verification was pending when this build was prepared. The test suite uses simulated provider responses. The saved review uses a local classification and makes no claim of live inference.

## Limits and authorship

A keyword match can mistake an empty template field for a detail. Different symptoms can share error names. A version mentioned in a report may refer to another component. Human verification is essential. Functional tests do not establish classification accuracy.

Built during the hackathon starting 30 December 2026 with AI-assisted development using Codex. See [the demo guide](DEMO.md) for the walkthrough and technical questions.
