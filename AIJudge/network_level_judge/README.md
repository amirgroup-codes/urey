# Earlier network-level judge

This folder holds an earlier judging protocol. One call compared the four configs (A-D) of a molecule and scored each whole network from 1 to 10 on seven criteria. The Supplementary Information prints its prompt, `judge_prompt_claude.md`.

The paper's reaction-level scores do not come from this protocol. They come from `../claude_judge.py`.

- `outputs/{model}/{Molecule}-Run{n}.md`: the archived judgments, with the tables and plots made from them.
- `extract_criterion_scores.py`: rebuilds those tables and plots offline (needs `numpy` and `matplotlib`). It overwrites files in the `outputs/` folder beside it, so run it on a copy of this folder.
- The script that issued the API calls is not included.
