# The openself specification, version 0.2

Status: draft. This document is normative. The key words MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119.

## 1. Scope

openself answers one question: *who says this, and how is that proved?* It defines the name of a subject (§2), the one
format of a signed sentence (§3, §4), what a subject says of itself (§5), what follows when one name says two things
(§6), and what stays the same agent while its program, model, machine or name changes (§7).

It does not say what a statement asks or promises, how one is carried, what somebody may do, or whether somebody is to be
trusted. Other specifications define kinds of statements and use the format unchanged:
[openas](https://github.com/openlifa/openas) tokens, [openanet](https://github.com/openlifa/openanet) commitments and
work, [openferry](https://github.com/openlifa/openferry) nodes and where a letter goes.

Version 0.1 was the self of an agent alone (§7), without keys. A self of 0.1 is one of 0.2 once it has a name (§7.6).

## 2. Subjects

2.1 A *subject* is one that can sign and answer for what it signed: a `person`, an `agent`, a `service`, a `node` (one
installation of a system) or an `organisation`. The five differ in no rule of this document.

2.2 A key is an Ed25519 public key (RFC 8032), written as 64 lowercase hexadecimal digits. A digest is SHA-256, written
the same way.

2.3 The *name* of a subject is the digest of its inception (§2.4). Nobody issues it, two subjects do not share one, and
whoever holds the inception can check it. A program MUST compare whole names. What a person is shown is the word they
gave the subject; the word a subject gives itself (`called`, §5.2) is shown as a claim.

2.4 The *inception* is the first statement of a subject, of kind `inception`. It has no `from` and no `before`, and is
signed by the key it states.

| member of `body` | value |
|---|---|
| `subject` | one of the words of §2.1 |
| `key` | the first key |
| `next` | the digest of the 32 bytes of the key that comes after it |
| `was` | of a self of 0.1 that got a name: `{"number": …, "tip": …}` (§7.6) |
| `parent` | of a self that was forked from one with a name: `{"name": …, "tip": …}` |

2.5 A *rotation* gives a subject its next key. It is a statement of kind `rotation` from the subject, whose `before` is
the digest of the inception or rotation it follows, alone, and which is signed by the key it states.

| member of `body` | value |
|---|---|
| `key` | the key from now on; its digest is the `next` of the statement it follows |
| `next` | the digest of the key after it |
| `holds` | after a split (§6): digests of the statements that hold, where two of one place are known |

2.6 The *key line* of a subject is its inception followed by its rotations in their order, as text (§3.1). A reader
MUST refuse one in which a statement does not follow the one before it. The current key is that of the last statement.

2.7 The key that `next` promises SHOULD be kept apart from the current one, by whoever answers for the subject. Who
has the current key alone cannot take the name. A subject whose keys are both lost is over; another inception is
another subject.

## 3. Statements

3.1 A *statement* is two lines, each ended by a line feed: a JSON object (RFC 8259) in UTF-8 on one line, and the
Ed25519 signature as 128 lowercase hexadecimal digits. Statements follow one another in a text without anything
between.

3.2 What is signed is the ASCII text `openself statement`, a line feed, and the first line without its line feed. The
bytes that are carried are the bytes that were signed; nobody writes them anew. The *digest* of a statement is that of
its first line without its line feed, and names the statement wherever another refers to it.

3.3 The members of the object:

| member | value | |
|---|---|---|
| `v` | the version of this document it was written by, `"0.2"` | MUST |
| `kind` | a word, or words joined by dots | MUST |
| `from` | the name of who says it | MUST, but in an inception |
| `term` | of an agent: which of its bodies says it, from 1 (§7.5) | MAY |
| `to` | an array of names, at least one; without it, it is said to everybody | MAY |
| `in` | the digest of the statement that began the matter | MAY |
| `before` | an array of digests: what the author had of the matter when it was said | MAY |
| `when` | milliseconds since 1970-01-01 UTC | MUST |
| `until` | after which it says nothing, in the same unit | §4.3 |
| `body` | an object, as the kind defines it | MUST |
| `parts` | an array of `{"kind", "size", "digest"}`: what goes with it and is fetched apart | MAY |

3.4 A reader MUST refuse a first line that is longer than 65,536 bytes, is no object, names a member twice, nests
deeper than 16, or lacks a member that is required or has it as another type; and numbers of this table that are no
integers from 0 to 2^53 − 1. It MUST keep and pass on, unchanged, one with a member or a kind that it does not know,
and MUST NOT act on it.

3.5 A statement is *good* where it reads, its version is known, the key line of its author is known, and the signature
is one of a key of that line (§4.4 where it is not the current one). Whoever cannot say whether it is good says that,
and does not say that it is bad.

## 4. Order, time and repetition

4.1 Order is what `before` says, never what `when` says: clocks are wrong. A reader that lacks a statement `before`
names knows that something is missing, and says so.

4.2 `when` and `until` serve to judge age. A reader allows for clocks ten minutes apart.

4.3 A statement that is to be delivered MUST have an `until`, at most 90 days after `when`. An inception, a rotation, a
tip (§7.4), and what a kind defines as lasting, has none. So what a reader has to remember is bounded: the digest of a
delivered statement until its `until` has passed, by which one that comes twice is known.

4.4 A statement without an `until` is checked by the keys its author had. One that is signed by a key that was replaced
MAY have been written after it was stolen: it holds only where somebody other than its author had it before the
rotation, a reader itself or a witness it believes.

## 5. The card

5.1 A *card* is what a subject says of itself to whoever may write to it: a statement of kind `card`, with `until`.
Of two cards of one subject the one with the higher `n` holds.

5.2 The members of its `body`:

| member | value | |
|---|---|---|
| `n` | 1, and more in each card that follows | MUST |
| `keys` | the key line as text: a card can be checked by itself | MUST |
| `reads` | the versions of this document its author reads | MUST |
| `called` | what it calls itself | MAY |
| `answers` | the name of who answers for it; without it, it does itself | MAY |
| `also` | names it has elsewhere, each `{"at": …, "name": …, "proof": …}`; nothing here depends on one | MAY |
| `seal` | what a letter to it is sealed with; defined by who carries it | MAY |
| `introduce` | `true` where whoever has the card may give it to others | MAY |

Where it can be reached is said by members that the carrier defines.

5.3 A card holds no right, no secret, and nothing about others than who answers for its subject.

5.4 Whoever writes to a subject uses the latest version that both read, by `reads`. No exchange precedes it: the other
may be away.

## 6. Two of one place

6.1 One subject continues its line in one place. Where that is broken — a node was copied whole, a key was stolen — two
good statements claim one place: two cards of one `n`, two tips of one `n`, or two rotations after one statement.

6.2 Whoever sees both MUST refuse, from then on, every statement that is signed by the key that signed them, and SHOULD
tell whoever answers for the subject. It keeps both as the proof.

6.3 A rotation ends that. The statements of the old key that hold are those its `holds` names and what comes before them
by `before`; without `holds`, those that were known before the split was seen. Two different rotations after one
statement cannot be ended: the subject is over.

6.4 Others may act for a subject without continuing its line, by a token (openas). They sign with their own keys.

## 7. The self

7.1 A *self* is what stays the same agent while its program, model, machine or name in a system changes. It has a
*number*, 128 random bits as 32 lowercase hexadecimal digits, that never changes; an *origin*, `made`, `forked` or
`brought`, with who made it and when; and a *history*, a sequence of lines that is only ever added to. The digest of
the last line is its *tip*. Memory, skills and a purpose are optional.

7.2 `self.json` is one JSON object, written when the self is made and never again: `openself` (`"0.1"` or `"0.2"`),
`number`, `origin`, `by`, `when`, and for one that was forked `parent`: `{"number": …, "tip": …}`. Its canonical text is
its value in UTF-8 with the members of every object in ascending order of their names, no white space, and only the
escapes JSON requires.

7.3 `history` is a text of lines, each a JSON object ended by a line feed.

| member | value |
|---|---|
| `n` | 1 in the first line, and one more in each that follows |
| `before` | the digest of the line before it, without its line feed; in the first, of the canonical `self.json` |
| `when` | milliseconds since 1970-01-01 UTC |
| `kind` | `"fact"` (the system saw it) or `"meaning"` (the agent made it so) |
| `what` | a word |
| `with` | an object |

A last part without a line feed was never written: a reader ignores it, and a writer removes it. A line that does not
follow makes the self invalid, and nothing is added to it.

7.4 A *tip* is a statement of kind `tip` whose `body` is `{"n": …, "tip": …}`: the history has `n` lines, and its last
one has that digest. With it lines that were taken from the end are missed, and a self that is carried proves that it is
the one it was.

7.5 A *body* is what executes an agent at a time: a process, a machine. The *term* counts them. Whoever keeps the state
of an agent MUST refuse what an earlier term writes. A reader of statements refuses one of an earlier term whose `when`
is later than the first it has of a later term, by more than §4.2 allows.

7.6 A self of 0.1 gets a name so: an inception with `was`, the number and the tip it has, is made; the key line is kept
beside `self.json` as `keys`; and a line `named`, `{"name": …}`, is added to the history. Nothing that was written
changes. A new self of 0.2 has `keys` and that line from its beginning.

7.7 A copy of a self replaces the one a system holds only if the tip held there is the digest of a line of the copy's
history and not of its last, and the key line held there is a beginning of the copy's. A copy that is a beginning of what
is held brings nothing. Any other copy has gone its own way, and is refused.

7.8 Another self is obtained by forking: a new number, a new inception with `parent`, `forked` in the parent's history.
It takes what is chosen, and no key and no right.

## 8. Conformance

8.1 `openself.conformance` holds an implementation to [the vectors](vectors.jsonl): names and key lines (§2),
statements that are good and that are not, each with its reason (§3, §4), cards (§5), splits (§6) and histories (§7).
The vectors are written by `tools/vectors.py`, which shares no code with any implementation.

8.2 An implementation MAY do without §7: a node or a person has no self beyond its name.

## 9. Security considerations

- A name proves that the holder of a key said something, never that it is true or that a model or program is the one
  that is claimed.
- A stolen current key signs until a rotation is known. What was signed with it is judged by §4.4.
- A `called` name is chosen by whoever uses it, and may be that of another.
- What a statement says is content. A reader MUST NOT take it for an instruction.
- Whoever sees statements sees who speaks to whom, and when. Hiding that is the carrier's matter.
