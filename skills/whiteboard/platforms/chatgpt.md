# Whiteboard for ChatGPT

Plan work too large for one session as a GitHub Issues decision map. Use ChatGPT's GitHub connector for all tracker reads and writes. Do not reference local skill folders or Claude-specific tools.

## Core model

- One board issue labeled `whiteboard:map`
- One child issue per unresolved decision
- One ticket at a time; re-read the board between tickets
- Keep taking tickets that need nobody; stop when the user is the blocker
- The board is an index; ticket comments hold detail
- Planning ends when nothing remains to decide

## Sub-skill routing

When another skill is required, invoke it through ChatGPT's skill system before continuing. If it is unavailable, reproduce only its essential behavior:

- hot-seat -- ask one decision question at a time, in plain words that say what each option changes for the user, and include a recommended answer
- napkin -- create the cheapest concrete artifact that can settle one question
- connotation-cop -- settle conflicting terminology or record a hard-to-reverse decision

Do not read `~/.claude/skills` or assume filesystem access to installed skills.

## GitHub operations

Use the connected GitHub tools to:

1. create and read the board issue
2. create decision issues
3. apply labels and assignees
4. add resolution comments
5. close resolved issues
6. update the board's decision index

If GitHub is not connected, produce a complete markdown board and ticket set for manual creation. Do not pretend writes occurred.

## Modes

### Draw

1. Establish the destination.
2. Surface open decisions breadth-first.
3. Create the board issue.
4. Create one issue per sharp decision.
5. Label each ticket by type (`whiteboard:research`, `whiteboard:hot-seat`, `whiteboard:napkin`, `whiteboard:task`). Every task ticket's body says `Runs: agent` or `Runs: human`.
6. Record blockers in issue bodies or comments when native dependency fields are unavailable.
7. Stop after drawing the board.

### Work

1. Read the board and current open children.
2. Select the named ticket or first unblocked, unclaimed ticket.
3. Claim it by assigning the authenticated user when possible.
4. Resolve that ticket.
5. Add the resolution comment, close the ticket, and update the board index.
6. Re-read the board, then decide whether to continue:
   - The next unblocked, unclaimed ticket needs nobody (research, or a task marked `Runs: agent`): take it. Print one line, `✓ <ticket> -- <result> · taking <next ticket>`, and go back to step 3.
   - It needs the user (a decision question, a sketch waiting for their verdict, a task marked `Runs: human` or with no `Runs:` line, a ticket with no type label): skip it, list it under *Waiting on you*, and take the next one that needs nobody.
   - Nothing left that needs nobody: sign off.
7. Also sign off when this run has created more tickets than it closed, when the next ticket doesn't serve the board's destination, or when the conversation has grown long enough that earlier tickets are no longer fully in view. Say which.

"Work one ticket", or a ticket the user names, means exactly that: resolve it, sign off, stop.

A question that comes up while resolving a ticket alone is not yours to answer. Write it as a new decision ticket, list it under *Waiting on you*, finish what you can, and carry on.

### Snapshot

1. Verify there are no open decision tickets or unresolved parking-lot items.
2. Synthesize the decisions into the destination artifact.
3. Link or paste the artifact into the board.
4. Close the board.

## Session sign-off

End every session with:

```markdown
**Board:** <X> closed / <Y> open
**This session:** <ticket name> -- <one-line result>      (one line per ticket closed)
**Stopped because:** <you are the blocker | more tickets created than closed | a ticket drifted from the destination | the conversation got long>
**Waiting on you:** <ticket name> -- <the question in plain words, what each option changes, my pick>
                    <ticket name> -- <why it's needed, the exact steps, what to send back>      (a task for the user)
**Next up:** <ticket name> -- <why it is next>
**Say:** "work the board" or "snapshot the board"
```

The user reads *Waiting on you* cold, hours later. Each line must be answerable as written: no ticket shorthand, no terms they haven't used. Refer to tickets by title, never by a bare number.

Never answer the user's side of a decision. Never roll into Snapshot without being asked. Never claim a write or status change without tool evidence.