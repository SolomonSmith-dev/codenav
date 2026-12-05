# CodeNav

Timed, scored practice at finding your way around a real open-source codebase that you have never seen.

## Language

### The code being searched

**Snapshot**:
A copy of one upstream open-source repo at one pinned commit, which players search.
_Avoid_: Mirror, dump, checkout

**Bundle**:
The built files of one Snapshot that the web app loads.
_Avoid_: Archive, package

### Tasks

**Task**:
One thing to find in one Snapshot, with its Accepted ranges. Its kind is locate a definition, locate a handler, locate a config default, or trace a call.
_Avoid_: Question, challenge, puzzle, exercise

**Task prompt**:
The sentence that tells the player what to find. "Prompt" alone is not used, because it also means model input.
_Avoid_: Question, prompt

**Accepted range**:
A file path with a first and last line. A Submit inside any Accepted range of the Task is correct.
_Avoid_: Answer key, solution, correct line

**Anchor**:
Text that must appear inside an Accepted range, which proves that the range still points at the right code.
_Avoid_: Marker, snippet

**Hint**:
A clue the player can ask for during an Attempt, at a cost in Score. A Task has at most three.
_Avoid_: Tip, clue

**Par time**:
The number of seconds in which a correct Attempt still earns the full time score.
_Avoid_: Time limit, timeout

**Task set**:
A fixed, ordered group of Tasks from one Snapshot that a player picks on the home screen.
_Avoid_: Level, course, round

### Playing

**Player**:
A person who practices with CodeNav. Players have no accounts.
_Avoid_: User account, student

**Attempt**:
One timed play of one Task by one player. It ends as correct, gave up or timed out.
_Avoid_: Run, session, try

**First attempt**:
A player's first Attempt at a given Task. Only First attempts count in History's correct rate and medians, because a repeat measures memory.
_Avoid_: Original run

**Submit**:
The player's choice of one line as the answer, made with the "This is the spot" control. A Submit outside every Accepted range is a Wrong submit.
_Avoid_: Guess, answer

**Score**:
A number from 0 to 100 for a correct Attempt, from its time against Par time, less costs for Hints and Wrong submits.
_Avoid_: Grade, points

**Navigation event**:
One recorded action inside an Attempt: opening a file, a search, a jump to a line, a Hint or a Submit.
_Avoid_: Log, telemetry

**Replay**:
The ordered view of an Attempt's Navigation events, shown on the result screen.
_Avoid_: Recording, trace

**History**:
All of one player's Attempts, with their medians and trend. It lives in that player's browser only.
_Avoid_: Profile, dashboard, leaderboard

### Making Tasks

**Proposal**:
A Task drafted by a model and not yet approved. No Proposal is ever shown to a player.
_Avoid_: Draft, candidate task

**Gate**:
One of the four checks a batch of Proposals must pass before any of it ships: the verifier, no answer leaked in the Task prompt, the reviewer model, and a human spot check.
_Avoid_: Filter, review step

**Approved task**:
A Task that has passed the Gates, or was written by hand and checked by the verifier, and is shown to players.
_Avoid_: Live task, published task

**Retired task**:
A Task that is no longer shown to players but stays in the task files.
_Avoid_: Deleted task
