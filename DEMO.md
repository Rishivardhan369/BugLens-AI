# BugLens AI · Round 2 demo

## Before screen sharing

Close .env, email and chat windows. Disable notifications. Run the tests, start BugLens and keep the presentation window at a readable zoom. Rehearse the real issue once. Export the review if you need a record. Open the saved case as a backup. Never show credentials.

## 90-second walkthrough

**0–15 seconds · The problem**  
“Imagine you maintain VS Code. Someone says a remote connection became read-only after an update. Is it a new problem, a known report, or a setup difference? We built BugLens to help you decide what to check first.”

**15–35 seconds · The report**  
Load #353796. Select Tavily + local rules and run the review.  
“The title mentions 1.151.0. We flag a possible regression, but we haven't tested that build. We ask which build last worked and whether both ends changed together.”

**35–60 seconds · The evidence**  
Open Evidence. If live results differ, describe the current results and switch to Saved review before quoting figures.  
“In our recorded test, GitHub found #353668. The titles shared only 21% of their filtered words. What caught our attention was the exact same error message. That gives us a lead. We still need to check the versions.”

**60–75 seconds · Why the web results matter**  
Expand Tavily.  
“Five links came back. One discussed write access to an extensions folder. That is a different problem from a read-only remote session. All five stayed out of the evidence list.”

**75–90 seconds · Human decision**  
Open Reply and edit a question.  
“The maintainer decides what to ask and whether to link the reports. Nothing is posted. GitHub and Tavily ran live in our test. This draft uses local rules while Nebius access is pending.”

## Judge questions

**How is this different from searching GitHub?**  
It combines issue search with web retrieval, compares reported versions and platforms, shows why links were excluded, and prepares a follow-up that a person can edit.

**Where does Nebius fit?**  
The combined mode sends the report and shortlisted sources to a chat model for classification, reasoning, questions and a reply. We tested the response handling with fixtures. We have not verified live Nebius inference.

**Did Tavily change the classification in this case?**  
No. The regression clue came from the title. Tavily supplied candidates for review. None supported this symptom strongly enough to include.

**How accurate is it?**  
We have functional checks and a small number of examples. We also checked ten public duplicate closures against a fixed title pool. Two known targets cleared the strict filter, another six were manual leads. We still need larger independent evaluation before claiming accuracy. A next evaluation would measure how often the top three matches contain a known duplicate and how often unrelated reports are linked.

**What could go wrong?**  
A shared error can have several causes. Templates can fool keyword checks. Two URLs can lead to the same video. A maintainer should inspect sources before responding.

**What did you build and how did you use AI?**  
Explain the parts you actually worked on. Disclose Codex assistance. Be ready to point to triage(), audit_web(), regression() and ai() in buglens.py and explain the data each receives.

**If connectivity fails**  
Select Saved review. Say “This is an abridged replay of our 31 December test. It makes no new network requests.” Use the fictional CSV case to demonstrate a fresh offline analysis.

## Optional 30-second offline example

Select **Large file upload**. Say “These two fictional titles share only one word, uploading. Our rules recognise that the app closing unexpectedly and crashing describe a similar symptom. We flag a possible duplicate. Three environment details differ, so we would keep the file and software versions constant and change only the operating system. The guide gives us a second check, the upload size limit.”

Click Evidence and show the two sources, then Reply. Explain that the fictional guide illustrates the interface. Use the saved VS Code review to explain what happened in the actual GitHub and Tavily test.

## Close the demo with a human decision

Scroll down in Triage to show the reproduction plan. Leave unperformed checks unticked. Open Reply, change the classification to Possible bug and write “The reports describe different setups. I need a controlled comparison before linking them.” Edit the draft, then export the review. Show how the original suggestion and the maintainer decision remain separate.

If asked about evaluation, run `python benchmark.py`. On 20 synthetic pairs the rules found nine of ten intended matches with two false alarms. These examples informed development. Explain one mistake. Real-world accuracy needs a larger independent set of maintainer-labelled reports.

## Verifying this revision

1. Select Large file upload. In Triage check the reported steps and environment comparisons. Keep unperformed tasks unchecked.
2. Open Reply, change the classification, add a note and edit one sentence. Click Export. Open the JSON and compare originalDraft, reply, review.finalLabel and review.note.
3. Load the full VS Code issue for a fresh run. Click Edit report to inspect template comments. Use Tavily + local rules, then open Evidence. Explain which signals qualified each result. If none qualified, show the rejected results. Avoid quoting old counts as current.
4. In combined mode an empty shortlist skips Nebius. A valid source number tells you which excerpt to inspect. It cannot prove the model interpreted it correctly.

## Release checklist

- Run `python -m unittest`, then `python check_ui.py` if Node is installed. Run both benchmark scripts before the demo.
- Start `python buglens.py`. Use the new browser tab. The local port changes on restart.
- If GitHub, Tavily or Nebius fails, show the status. Switch to the saved review and identify it as a reconstruction, or use Large file upload for a fresh local run.
- Keep the public repository link ready. Check the actual Unstop submission form for required fields. Keep .env and local exports private.
