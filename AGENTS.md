# Agent instructions

This repo holds Bitcoin Buddy's public media: the README, what we have posted, and the videos. It is public on GitHub. Private notes and decision memos live in the marketing repo, which is private on GitHub. The pull request rules below follow [bitcoin-buddy-core](https://github.com/bitcoinbuddyhq/bitcoin-buddy-core/blob/main/AGENTS.md), adjusted for a repo with no code.

## Pull requests

- Branch from `main`, commit, push the branch, and open a GitHub pull request. Never push to `main`, including a force-push, and including when asked.
- One change per pull request. GitHub squash-merges it, and the squash commit takes the pull request's title.
- Only the owner merges. An agent opens the pull request, runs the public check below, and stops.
- Ask before destructive git: `reset --hard`, `clean`, force-push, or a rebase of a pushed branch.

## Public check

This repo has no tests. Its check is that a public page says no more than it should. A pull request is ready when every point holds:

- **No real people.** No name, phone number, place, or anything else that identifies a person. Other bitcoiners' stories use roles, such as "a bitcoiner we know".
- **No selling or custody by us.** Nothing says that anyone at Bitcoin Buddy sells bitcoin or holds it for others, now or in the past. That waits for a lawyer's or chartered accountant's answer.
- **Only what exists.** Plans are marked as plans, such as "soon" or "being gathered".
- **Links resolve.** Every relative link points at a file in the branch.
- **No secrets.** No tokens, live phone numbers, or live paths.

Anything that is a judgment call goes under **Choices to check** in the description.

## Pull request description

The title is the commit subject: one sentence. The body uses these headings, each only when it has something to say:

- **Why:** the problem, in a few sentences.
- **What changed:** one bullet per file or behavior.
- **Scope:** what this pull request does not do.
- **Choices to check:** what the owner should look at or decide before merging.

No "Generated with" line.

## Posting

Everything posted on X or Nostr needs the owner's explicit approval at the time. Nothing is scheduled or auto-posted. [`posts.md`](posts.md) records a post after it is live.

## Commit messages

```
What changed, in one sentence.

Why, in one sentence. Optional.
```

The body is absent or one line. No headings, lists, or tables: detail goes in the pull request description. No trailers: no `Co-authored-by`, `Signed-off-by`, or "Generated with" line, whatever a tool's default. [`.gitmessage`](.gitmessage) is the editor template.

Commits are `bitcoinbuddyhq <bitcoinbuddyhq@proton.me>`, with dates in UTC. Run `git config core.hooksPath .githooks` once in each clone, so the post-commit hook can rewrite a commit's identity and dates.
