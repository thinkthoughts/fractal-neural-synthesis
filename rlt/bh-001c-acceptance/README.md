# RLT-BH-001C: acceptance and final PR text

**Independent VPS acceptance: PASS, 70/70.** Reported by Dan Hawkley on 23 December 2026, with all internal checksums matching. The VPS archive
has not been received or inspected in this session. `ACCEPTANCE.json` marks the source of each field.

| Item | Commit |
|---|---|
| PR candidate | `63f5a2454754d63133f625e85ca04848645ec16f` |
| Evidence candidate | `5ca9887698775405da438166bba95a21100f9c62` |
| Upstream master, rechecked 23 December 2026 | `2a93fe5e2dc071697514998f0df4abe8d5d9f402`, equal to the candidate's parent |

Both sealed candidates are unchanged. [PR-BODY.md](PR-BODY.md) is the final description and replaces the draft in `rlt/bh-001c/`.
The pull request has not been opened.

## Finding C-F1, after acceptance

The header comment of the contributed file says that √S lies outside Z[i]. That is wrong for the published circuit: L·m = 80 is even, so
√S = (∏ D)·2^40 is an integer. The right reason is that 1/√S is a fraction. No theorem or proof depends on the sentence.

- `PR-BODY.md` already uses the correct reason.
- `header-comment.patch` corrects the comment and the matching checksums. It leaves every declaration, line number and proof as it was, and
  upstream's Lean CI checks pass with it. It has not been applied to the candidate.
- Applying it creates a new candidate commit, which needs a new acceptance run.

The PR text also now says that S > 0 is *proved assuming* every q ≠ 0. The draft said it *needs* that, which is stronger than the truth.

## Opening the pull request

Title: `feat(lean): prove whole-circuit unitarity for the Paper 7 brickwork`

```bash
gh pr create --repo pCwOrM/fractal-neural-synthesis --base master --head thinkthoughts:rlt-bh-001c \
  --title "feat(lean): prove whole-circuit unitarity for the Paper 7 brickwork" \
  --body-file rlt/bh-001c-acceptance/PR-BODY.md
```

The two integrity confirmations in the description are Dan's statements, made by opening the pull request.
