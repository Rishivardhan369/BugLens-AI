# What the duplicate check measures

The public Flutter issue pages linked below explicitly identify a duplicate target in their closure history or discussion. We selected these searchable examples for a small reproducible check. The title snapshots in `flutter_pairs.json` use at most 25 words per title. Their authors retain attribution through the linked reports. Titles and closure status can change.

For each of ten reports, `python real_check.py` ranks the ten distinct target titles with the same evidence function used in BugLens. The known target is always present. IDs, labels, comments, bodies and dates are excluded from scoring. A tied candidate receives its least favourable rank. Each query has only one known positive. Other candidates have unknown labels. This controlled pool includes reports from different dates and does not simulate chronological retrieval.

| Report | Duplicate target | Rank before filtering | Where the target appeared |
| --- | --- | ---: | --- |
| [#164936](https://github.com/flutter/flutter/issues/164936) | [#163532](https://github.com/flutter/flutter/issues/163532) | 4 | Missed |
| [#162813](https://github.com/flutter/flutter/issues/162813) | [#160854](https://github.com/flutter/flutter/issues/160854) | 2 | Missed |
| [#192530](https://github.com/flutter/flutter/issues/192530) | [#115414](https://github.com/flutter/flutter/issues/115414) | 1 | Manual lead |
| [#179787](https://github.com/flutter/flutter/issues/179787) | [#124205](https://github.com/flutter/flutter/issues/124205) | 1 | Manual lead |
| [#167714](https://github.com/flutter/flutter/issues/167714) | [#105395](https://github.com/flutter/flutter/issues/105395) | 1 | Manual lead |
| [#171337](https://github.com/flutter/flutter/issues/171337) | [#169394](https://github.com/flutter/flutter/issues/169394) | 1 | Manual lead |
| [#192489](https://github.com/flutter/flutter/issues/192489) | [#191069](https://github.com/flutter/flutter/issues/191069) | 1 | Manual lead |
| [#195144](https://github.com/flutter/flutter/issues/195144) | [#175041](https://github.com/flutter/flutter/issues/175041) | 1 | Evidence |
| [#163829](https://github.com/flutter/flutter/issues/163829) | [#110381](https://github.com/flutter/flutter/issues/110381) | 1 | Evidence |
| [#183990](https://github.com/flutter/flutter/issues/183990) | [#179857](https://github.com/flutter/flutter/issues/179857) | 1 | Manual lead |

The known target ranked in the top three in nine cases. Two qualified for evidence. Six more appeared in a separate manual list, which also contained six other unlabelled links. Two known targets were missed. Showing a link for human inspection does not count as an automatic duplicate decision.

The review list was introduced after inspecting the strict filter results. This is an exploratory check with a small, selected sample. It cannot estimate real-world precision, end-to-end recall or provider performance. The separate synthetic benchmark uses development examples. Its results should never be presented as independent validation.

For a stronger future test, lock the rules before collecting a larger sample across repositories, include reports with no duplicate, and ask independent reviewers to assess returned links without seeing the predicted labels.
