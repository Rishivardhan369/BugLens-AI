# BugLens AI · Hack the New Year 2027
Works on My Machine. A review desk for open-source maintainers. Compare reports against previous issues and documentation, surface missing details and draft a reply for human review. Never run a reporter's code or automatically post decisions.

Built from scratch on 30 December 2026 with Codex assistance.

## Start on Windows
Use Python 3.9 or newer and Git. No pip installation needed.

    git clone BugLens.bundle BugLens
    cd BugLens
    python -m unittest -v
    python buglens.py

To use the standalone file, just run python buglens.py. A browser opens at a random loopback port. Keep the terminal open. Ctrl+C stops it. If the window doesn't open, use the URL printed in the terminal.

## Live demo
1. Create a file named .env beside buglens.py. Use VS Code or Notepad and choose All Files to avoid a .txt extension. Keep keys local. Set the model to a chat model available in your Nebius Token Factory account. An event promo code is not an API key.

       NEBIUS_API_KEY=replace_me
       TAVILY_API_KEY=replace_me
       NEBIUS_MODEL=Qwen/Qwen3-30B-A3B-Instruct-2507

2. Restart. Expand Connect Nebius and Tavily. Configured means present, not validated.
3. Import a public GitHub issue URL, or select Custom issue and type a title, description and optional owner/repo. Review the text and remove secrets. Local redaction is incomplete. Public, non-sensitive reports only.
4. Select Live and click Analyse. GitHub receives repository queries, Tavily receives title and repository, Nebius receives issue text and selected snippets. Live use may consume credits. GitHub import is unauthenticated and subject to rate limits.
5. Confirm both Tavily and Nebius say OK and inspect the linked sources. HTTP 401 suggests checking keys, 404 can indicate a model or URL problem, 429 means wait or check quotas. Invalid model output triggers a visible rules fallback. No outside code runs. Treat all suggested replies and external links as untrusted. Never paste secrets or user data into a demo.
6. Edit the reply and export JSON. This app has no database or GitHub write access. A local demo is for rehearsal only and does not meet the live integration requirement.

## 90-second pitch
“When someone says ‘CSV export is broken’, the hard part is figuring out whether it is the same bug another contributor already reported. BugLens gives maintainers the evidence to make that call.”

Show the local fictional CSV example. Compare the accented characters report with the unrelated blank cells report. Both mention CSV, only one mentions the symptom. Title overlap is shared unique title terms divided by all unique title terms after filtering. It is not a probability.

Switch to a public issue, import it and run Live. Explain how GitHub finds candidates, Tavily adds documentation and discussions, and Nebius compares context to draft questions and a reply. Open a source to check it. Edit a sentence, export the review, and show that nothing has been posted. Close with “The maintainer decides whether to link, reproduce or ask for details.”

## Evaluation and limits
Run python -m unittest -v. Tests use simulated service responses. For the live rehearsal, compare a known duplicate, an incomplete issue, and two superficially similar reports with different causes. Record whether the suggested sources support each decision. Do not claim accuracy from these examples. The checklist uses keywords and may miss details or count empty template headings. Searches may miss matches. Source numbers are checked for range, not truth. No bug is automatically verified.

## Publish when ready
Create an empty GitHub repository without README, license or templates. Clone the bundle first and run the following inside that clone. Do not import earlier project history. Replace OWNER and REPO.

    git log --reverse --format="%h %ai %s"
    git status --short
    git remote set-url origin https://github.com/OWNER/REPO.git
    git push -u origin main

Confirm .env is never tracked, use your own Git identity for future commits, and follow event disclosure rules. The original commits use a generic BugLens Team author.

## v2 · Demo without provider keys
Open Browse open GitHub issues and load a public owner/repo. GitHub returns up to 30 recently updated open items including pull requests, which we filter out. The list orders issues by detected report fields then comments, not severity. Select a report and click Analyse issue in GitHub mode. Only GitHub receives requests in this mode. It searches for the first recognised error name or up to three title words. No results does not rule out a duplicate.

Compare the text clues side by side. An error name like ValueError can have unrelated causes. Reported platforms may include working environments too. Inspect the links and ask for the smallest example before deciding. Recent reviews stores eight original results in page memory only, without draft edits. Export before switching reviews. Use the Live mode for the mandatory Nebius and Tavily demonstration.

## GitHub request errors
A 403 can have different causes. Inspect the message in the app and observe any retry time. GitHub requests use a short in-memory cache and pause on a server cooldown. To use authentication, optionally set BUGLENS_GITHUB_TOKEN in your local .env to a fine-grained token restricted to read-only public resources. Never use a token with private repository access or write permissions. Restart the app after changing .env. Do not share secrets or include them in screenshots. Redirects from GitHub are disabled. Use current repository names.

## Round 2 · Sponsor integration and verification

**Nebius verification pending at packaging.** GitHub retrieval has been demonstrated on real issues. Both partner calls are implemented. The automated tests simulate their responses. Live partner results require separate verification.

### What runs
- GitHub mode searches public issues and compares reported messages, versions and platforms locally.
- Tavily + local rules uses the public issue title and repository to search for documentation and discussions through Tavily Search. It combines those results with GitHub candidates, excludes the current report, removes duplicate URLs and ranks excerpts. Source badges identify the retrieval service. A successful search may leave zero relevant sources. The draft uses Python rules. This mode never calls Nebius.
- Live mode uses the same retrieval path. The server sends the reviewed report and selected excerpts to the configured Nebius Token Factory chat model. The prompt requests a classification, explanation, follow-up questions, draft reply and source numbers. The server checks the label and citation indices, then presents the draft for human review. A model error switches to labelled local rules. A valid source number alone does not establish that the cited text supports the claim.

### Rehearsal
Keep the existing GitHub token in the ignored .env file. Add TAVILY_API_KEY only if available and restart. Import a public issue first, then choose Tavily + local rules. Check Tavily status, retained sources and excerpts. Use Export review to preserve a redacted example after reviewing it for sensitive information. Once Nebius access is available, add NEBIUS_API_KEY and NEBIUS_MODEL, restart and choose Live. Confirm both services show OK and the engine reads Nebius. Disclose unavailable services and never label a simulated response as a live call.

For VS Code #353796, ask whether #353668 has the same quoted symptom. Even with a matching message, the cause and affected versions remain unverified. No untrusted code runs, and no reply is posted.
