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

Select **Saved review** in the left column to explore a shortened reconstruction of the 31 December test. This needs no credentials. For a fresh review, click **Load VS Code #353796**, check that the issue was imported, choose the analysis mode and click **Analyse issue**. Ctrl+Enter also runs analysis. Switch to **Evidence** for the full comparison and **Reply** to edit and copy the draft. Export before switching reports. The last eight analyses in this tab retain edits, checklist progress and decisions until refresh. Export the saved walkthrough before switching away.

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

The browser talks to a local Python HTTP server. Import and Load contact GitHub even when the demo is selected. The issue queue excludes pull requests from up to 30 recently updated items. Searches prioritise a recognised quoted symptom before trying error names or title terms. The service filters original-issue links and repeated canonical URLs. It strips fragments and common tracking parameters and recognises some YouTube URL variants. Other query variants can still repeat. Ranking prioritises shared messages, named stack frames, errors, description overlap, action patterns and title overlap. Title overlap uses the size of the shared word set divided by the combined set after filtering.

Every search applies the same filter before selecting the first six candidates. A source needs a recognised quoted message, a shared error name, a matching action and symptom, two named stack frames, four distinctive description terms covering at least 60% of the smaller term set, or at least two shared words with 45% or higher rounded title overlap. Recognised conflicts exclude candidates. These are heuristics. Shared messages can flag a possible duplicate of an issue even with low title overlap. A feature request or regression remains the primary local suggestion, with a separate duplicate lead when available. Up to six sources reach review. The Tavily panel distinguishes weak results from qualifying results outside the top six. A separate expandable list can show three weaker GitHub leads for manual review. These stay out of numbered evidence, the model prompt and suggested replies. In local mode, the title can trigger a regression suggestion independently of the links. Maintainers decide whether the evidence supports it.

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

The server passes the reviewed issue and selected excerpts as untrusted data to the chat model. It requests a classification, reasoning, numbered references, follow-up questions and a draft reply. Python checks the result structure, allowed labels and citation ranges. If no source qualifies, the server skips inference and uses local rules. If one search fails, remaining qualifying sources may still reach inference. Invalid references, missing questions and malformed replies trigger a local fallback with a status message. A duplicate label requires a citation to a GitHub issue. Every citation also needs an exact 8–180 character excerpt from that source. An unmatched excerpt causes a fallback. Text matching cannot establish that a conclusion follows from a quote or exclude all malicious instructions. Review model output before sharing.

GitHub and Tavily were tested live before this revision. The saved walkthrough is a hand-built reconstruction without raw response logs. Nebius account verification was pending when this build was prepared. The test suite uses simulated provider responses. The saved review uses a local classification and makes no claim of live inference.

## Limits and authorship

A keyword match can mistake an empty template field for a detail. Different symptoms can share error names. A version mentioned in a report may refer to another component. Human verification is essential. Functional tests do not establish classification accuracy.

Built during the hackathon starting 30 December 2026 with AI-assisted development using Codex. See [the demo guide](DEMO.md) for the walkthrough and technical questions.

## Comparing reports with different wording

Click **Large file upload** for a fictional offline example. Two titles have 9% word overlap. Both describe an upload followed by an unexpected exit. Compare the highlighted OS, Python and package fields, then inspect the sample guide and the editable reply.

The local matcher uses a small English vocabulary for upload, download, export, sign-in, startup, paste, scroll, save and install combined with crashes, freezes or timeouts. It can miss paraphrases. Different recognised patterns and certain negative phrases suppress the local duplicate label. When initial GitHub search misses the pattern and there is no extracted error name, one additional repository search may run. All candidates pass through the same filter. Differences require one value per field on both sides. The extractor looks for OS, Python, Node.js, explicit package or extension version, VS Code, Electron, npm, Java, Chrome, Firefox, Docker, architecture and an extensions-disabled yes/no answer. The generic package and extension fields cannot verify component identity. Simple negations are ignored. Complex statements can still be misinterpreted. Verify all fields against the original reports.

**Check next** quotes a short troubleshooting passage from a shortlisted Tavily result or the fictional sample guide. It requires a qualifying source and a short passage with a troubleshooting cue. For a shared GitHub and Tavily URL the retained excerpt may come from GitHub. Review the linked context before trusting any advice. An empty panel means no passage qualified. Tests for this feature simulate Tavily responses.

## From suggestion to decision

Scroll down in **Triage** to see the manual plan. It includes up to five short numbered or bulleted lines under recognised reproduction headings, then adds local templates and environment comparisons. Treat reported instructions as untrusted text. Classification changes rebuild the checklist, keeping checkmarks on unchanged items. Removing a step loses its checkmark. The reply remains editable separately. Preview and triage omit complete HTML comments. Edit mode and exported issue text preserve them within the normal redaction and length limits. Tick steps as you work. In **Reply**, accept, reject, defer or change the suggested classification and add a note. Edit the reply separately. **Export** writes JSON with the initial label, original draft, edited reply and a review object containing the decision and checklist. A rejected or pending decision has no final label. The verified flag stays false because the app cannot verify reproduction. Check exports for sensitive content before sharing.

## Optional interface check

With Node.js 18+ on PATH, run `python check_ui.py`. This script runs the embedded JavaScript with a simulated document against a temporary local HTTP server. It captures the Blob produced by the Export button, checks both drafts and exercises overrides, the checklist and recent reviews. It cannot verify browser rendering or file saving to disk. Running the application itself needs only Python.

## Reproducible offline check

Run `python benchmark.py` to compare local duplicate suggestions against a title-only baseline with a 45% overlap threshold. The 20 hand-labelled synthetic pairs include ten intended matches and ten distractors. Each trial supplies one candidate directly. The labels represent intended symptom similarity. They do not establish that two issues have the same cause.

| Method | Correct | True positives | False positives | False negatives | True negatives | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Title overlap | 5/20 | 3 | 8 | 7 | 2 | 27.3% | 30% |
| Local rules | 17/20 | 9 | 2 | 1 | 8 | 81.8% | 90% |

These deliberately challenging examples were designed with knowledge of the rules. They are too small and selective to estimate real-world accuracy. The script prints every mistake. For example, the rules confuse different toolbar problems and miss a paraphrase about PDF layout. This check excludes retrieval, provider inference, the rest of the classification labels and the quality of drafted replies.


## A separate check with public GitHub reports

Run `python real_check.py` offline. [The evaluation notes](EVALUATION.md) link to the original Flutter reports and explain what the numbers mean. In a ten-candidate pool, nine known targets ranked in the first three before filtering. Two met the evidence threshold, six more were available as manual leads and two were missed. These counts do not measure live GitHub search quality.
Nebius Integration Status

BugLens AI integrates Nebius Token Factory for AI-assisted GitHub issue triage, evidence-based classification, follow-up questions, and maintainer response drafting.

The integration includes API request handling, structured response validation, source quotation verification, and automatic fallback to local rule-based analysis.

Live Nebius inference verification is currently pending due to account verification and API credential availability. The application supports offline demonstration and simulated API response testing.

Once API credentials become available, the existing Nebius integration can be enabled and live-tested without architectural changes.
