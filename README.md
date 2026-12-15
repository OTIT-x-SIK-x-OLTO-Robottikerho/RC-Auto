# RC-Auto

OTiT X SIK X OLTO Robotics club RC car

## 1. Install the tools

You need **git** and **[uv](https://docs.astral.sh/uv/)** on both your laptop and the Pi.
uv installs the right Python (3.14) for you.

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Open a new terminal afterwards so `uv` is found.

## 2. Get the code

```bash
git clone git@github.com:OTIT-x-SIK-x-OLTO-Robottikerho/RC-Auto.git
cd RC-Auto
uv sync
git config core.hooksPath .githooks
```

- `uv sync` creates `.venv/` and installs everything (on the Pi it also installs `lgpio`).
- The last line turns on the pre-commit hook: tests run before every commit.

## 3. Run the tests (any computer)

```bash
uv run pytest -q
```

Tests use fake (mock) pins, so nothing needs to be connected.

## 4. Drive the car (on the Pi)

Needs a desktop session on the Pi (keyboard and screen attached, or remote desktop).
Open a terminal there:

```bash
cd RC-Auto
uv run python -m logic.drive
```

Click the small window that opens; it must have focus to drive.

| Key | Action |
|---|---|
| hold `W` / `S` | forward / backward (ramps to 40 % in 1 s) |
| add `A` / `D` | curve left / right |
| hold `A` / `D` alone | turn on the spot |
| `Space` | emergency stop (release all keys to drive again) |
| release / leave window | stops at once |
| `Q` / close window / Ctrl+C | quit |

A game controller works too, together with the keyboard:

| Controller | Action |
|---|---|
| left stick up / down | forward / backward |
| left stick left / right | steer (alone: turn on the spot) |
| button 1 | emergency stop |
| button 7 | quit |

If the controller disconnects, its inputs are cancelled at once (the car stops unless a key
drives it) and a message is printed. After it reconnects, release the stick and buttons once to
drive again. Axis and button numbers differ between controllers; change them in `logic/config.py`.

Keys, speeds and timings are in `logic/config.py`. **Test with the wheels off the ground first.**

Try it on a laptop without hardware:

```bash
GPIOZERO_PIN_FACTORY=mock GPIOZERO_MOCK_PIN_CLASS=mockpwmpin uv run python -m logic.drive
```

## 5. Hardware

Two DFRobot DRI0041 drivers (left, right side), two FIT0186 12 V motors each. Wiring guide comes
later; pin numbers are in `parts/motor/pins.py`. Never connect the motor's encoder wires (5 V) straight to the Pi.

## 6. How we work

Every requirement from the group document goes through these steps:

1. **Plan** – The lead adds a sub-issue for the requirement under the module's parent issue.
   If it needs another one done first, mark it "blocked by".
2. **Claim** – Pick an open, unblocked sub-issue, assign yourself and press "Create a branch".
3. **Spec + tasks** – `openspec new change <name>` creates the change folder.
   `openspec instructions <proposal|specs|tasks> --change <name>` shows what to write;
   `openspec validate <name>` checks it.
   Example: `openspec/changes/archive/2026-12-09-motor-keyboard-drive/`.
4. **Tests + code** – Follow `tasks.md`: write the test first, then the code. Tick tasks when done.
5. **Review** – Open a PR with `Closes #<issue>`. Tests run on GitHub; one teammate approves.
   If `main` has moved on, press "Update branch".
6. **Finish** – Do the hardware check on the Pi, then "Squash and merge". Afterwards run
   `openspec archive <name>` on `main` and push it.

Spec changes (only files under `openspec/`) need no PR: commit and push them straight to
`main`. Code changes always go through a PR; never push code straight to `main`.

## Project layout

```
parts/    one folder per car part (motor, ...)
logic/    connects the parts and runs the drive loop
tests/    tests with mock pins
openspec/ specs, designs and tasks
```

See `CLAUDE.md` for code style and project rules.
