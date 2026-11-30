# Clipboard

<p align="center">
  <img src="../../docs/media/clipboard/front.svg" alt="Clipboard card front: Just the message, on your clipboard, ready to paste." width="48%">
  <img src="../../docs/media/clipboard/back.svg" alt="Clipboard card back: copies the draft word for word without the chatter around it, plain text for chats and plain plus rich text for emails" width="48%">
</p>

> **TL;DR:** After Claude drafts a text, a Slack post or an email, say "copy that". Only the message lands on your Mac clipboard, word for word, without Claude's notes around it. Chat messages go on as clean plain text. Emails also go on as rich text, so bold headings and links survive a paste into Gmail.

## Say this

`/clipboard` · `copy that` · `copy it` · `copy the email` · `put it on my clipboard` · `clipboard it`

Pick one of several drafts: `/clipboard the email` · `/clipboard the one to Sam` · `/clipboard 2`. Change it first: `/clipboard make it shorter`.

It only copies when you ask. Copying replaces whatever you already had on the clipboard, so it never does it on its own.

## How it runs

```mermaid
flowchart LR
    F["Find the draft<br/><i>message only, word for word</i>"] --> P{"Where is it going?"}
    P -->|"text · Slack · DM"| T["Plain text"]
    P -->|"email · doc"| R["Plain + rich text"]
    T & R --> C["clip.sh copies it<br/>and reads it back"]
    C --> Y["One-line reply"]

    classDef step fill:#E3E7EE,stroke:#1D1A16,color:#1D1A16
    classDef gate fill:#1D2433,stroke:#1D1A16,color:#F6F1E7
    classDef out fill:#F6F1E7,stroke:#1D1A16,color:#1D1A16,stroke-width:3px
    class F gate
    class P,T,R,C step
    class Y out
```

## The two formats

| | Plain text | Plain + rich |
|---|---|---|
| **For** | Texts, iMessage, Slack, RingCentral, DMs, anything unknown | Emails, or anything going into Gmail, Outlook or a doc |
| **Markdown** | Stripped: `**bold**` becomes `bold` | Kept as real formatting: bold underlined headings, links, lists |
| **Links** | Never dropped: `label: https://url` | Clickable link text |
| **Subject line** | Not copied | Not copied; shown in the reply to grab separately |

## What you get

One line, never a repeat of the message. When the conversation says where the message goes, the line names that too:

```text
Copied: the email to Sam (plain + rich).
`Re: Thursday's walkthrough`
```

- **Script failed:** the exact error, then the plain version in one fenced block to grab with `/copy`.
- **No Mac clipboard here** (Windows, Linux, Cowork or a cloud session): the plain version in a fenced block, with a note to use the copy button.

<sub>The recipient and subject are fictional.</sub>

## Stat sheet

| | |
|---|---|
| **Input** | The most recent draft, or the one you name |
| **Output** | The message on the clipboard, checked by reading it back |
| **Never** | Rewords, tightens, copies a draft it knows is out of date, or writes a message just to have something to copy |
| **Runs on** | macOS only (uses the Mac clipboard). Anywhere else it shows the cleaned-up message in one block to copy by hand. In a remote session, the copy lands on the computer running the session, not your phone |
| **Ships with** | `SKILL.md`, `scripts/clip.sh`, `scripts/clip.js` |

## Plays well with

- **[elihadhd](../elihadhd/)**: short drafts, then one word to copy them

---

<sub><a href="../../README.md#skill-index">← All skills</a> · <a href="SKILL.md">Read the SKILL.md</a></sub>
