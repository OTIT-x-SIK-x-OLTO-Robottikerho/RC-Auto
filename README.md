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
| R2 (gas) | forward; the further you press, the faster. Release = stop |
| L2 | slows the car down, and reverses when R2 is not pressed; the further, the harder |
| left stick left / right | steer, a small push turns a little (up / down does nothing) |
| button 1 | emergency stop |
| button 7 | quit |

If you use the controller from the FabLab, remember to put its switch (top edge) on **X**. In D
mode the triggers are buttons and the program stops with an "invalid joystick axis" error. New
batteries can reset it to D mode.

No pedal pressed = the car stops, whatever the stick does. This is the base layout; you can
change which axes do what in `logic/config.py` (see the comments above `controller_gas`).

If the controller disconnects while R2 or L2 is pressed, the car makes an emergency stop (like
Space: release every input to drive again). If it disconnects with no pedal pressed, only its
inputs are cancelled. A message is printed. After it reconnects, release the stick, R2, L2 and
buttons once to drive again.

**Test with the wheels off the ground first.**

### Start it over SSH (controller on the Pi)

No screen needed: plug the controller into the Pi, then from your laptop:

```bash
ssh <user>@<pi-address>
cd RC-Auto
SDL_VIDEODRIVER=dummy uv run python -m logic.drive
```

`SDL_VIDEODRIVER=dummy` runs without a window, so only the controller drives (the keyboard
messages can be ignored). Ctrl+C in the SSH terminal or controller button 7 quits. If the SSH
connection drops, the car stops and the program exits.

### Start it at boot

Run once on the Pi (the code must be in `~/RC-Auto`):

```bash
mkdir -p ~/.config/systemd/user
cp ~/RC-Auto/rc-auto.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now rc-auto
sudo loginctl enable-linger $USER   # start at boot without logging in
```

The car program now starts at every boot; plug in the controller (before or after) and drive.
Release the stick and buttons once before it drives. Over SSH:

| Command | What |
|---|---|
| `systemctl --user status rc-auto` | is it running |
| `journalctl --user -u rc-auto -f` | its messages |
| `systemctl --user restart rc-auto` | start again (e.g. after button 7 quit it) |
| `systemctl --user stop rc-auto` | stop it (car stops) |
| `systemctl --user disable rc-auto` | no more start at boot |

Stop it before running `uv run python -m logic.drive` by hand: only one program can use the pins.

### Change the settings (no programming needed)

All settings are in one file: `logic/config.py`. Open it in any text editor (VS Code, nano,
Mousepad). Each setting is one line, `name: type = value  # what it does`. Change only the
**value** after `=`, save the file and start the car again; the new value is used from the next
start.

- `True` / `False` switch something on or off (capital first letter).
- Numbers use a dot: `0.4`, not `0,4`.
- Key names are in quotes, lower case: `"w"`, `"space"`, `"up"`.
- Leave the name, the `:` part and the `#` comment as they are.

| Setting | What it does | Default |
|---|---|---|
| `use_keyboard` | `False` = keyboard does not drive (Space and `Q` still stop and quit) | `True` |
| `use_controller` | `False` = game controller does not drive | `True` |
| `max_speed` | top speed, `0` to `1` (1 = full power) | `0.4` |
| `ramp_time` | seconds to speed up from 0 to top speed | `1.0` |
| `steer_gain` | how hard the car turns, `0` = no steering | `0.5` |
| `brake_time` | seconds the motor brakes before it reverses (at least `0.1`) | `0.15` |
| `left_inverted` / `right_inverted` | `True` if that side spins backward on forward | `False` |
| `keys` | which key does what | W/S/A/D, Space, Q |
| `controller_gas` / `controller_brake` | axis number, resting value and fully pressed value of the gas and brake pedals (`AnalogInput(axis, rest, full)`); axes only, check with `jstest` | R2 `(5, -1.0, 1.0)` / L2 `(2, -1.0, 1.0)` |
| `controller_pedal_threshold` | how far (`0` to `1`) a pedal must be pressed to count | `0.1` |
| `controller_steer_axis` / `controller_steer_right_is_negative` | stick axis for steering / flip it if the car steers the wrong way | `0` / `False` |
| `controller_deadzone` / `controller_curve_exponent` | stick part (`0` to `1`) that counts as centred / how soft small pushes are (`1` = linear) | `0.15` / `2.0` |
| `controller_buttons` | button numbers for emergency stop and quit | `1`, `7` |

The other settings (`watchdog_time`, `loop_period`, `pwm_frequency`) are safety and timing
values; leave them unless a programmer asks you to change them.

The program checks every value when it starts. If one is wrong (for example `max_speed = 1.5`
or the same key twice), it does not start and prints which setting to fix. If you break the
file, get the original back with `git checkout logic/config.py`.

Try it on a laptop without hardware:

```bash
GPIOZERO_PIN_FACTORY=mock GPIOZERO_MOCK_PIN_CLASS=mockpwmpin uv run python -m logic.drive
```

## 5. Hardware

Two DFRobot DRI0041 drivers (left, right side), two FIT0186 12 V motors each. Pin numbers are in `parts/motor/pins.py` (GPIO = BCM number, header pin in brackets):

| Wheel | IN1 | IN2 | PWM (enable) |
|---|---|---|---|
| Front left | 24 (18) | 25 (22) | 23 (16) |
| Rear left | 27 (13) | 22 (15) | 17 (11) |
| Front right | 16 (36) | 6 (31) | none |
| Rear right | 26 (37) | 13 (33) | none |

The right wheels have no PWM wire: the driver holds their enable high and the speed is set by PWM on
IN1/IN2. Their IN1/IN2 are swapped in `pins.py` because of how they are wired, so a positive value
drives forward. Check one wheel with the wheels lifted:
`uv run python -m parts.motor.spin_one IN1 IN2 [PWM]`. Never connect the motor's encoder wires (5 V) straight to the Pi.

## 6. How we work

Want to contribute? Check the issues board, pick one issue and put it on PR review. If there are
no issues you like, or you have suggestions, come to the robotics club on Tuesdays or ask in the
Discord / Telegram group chat.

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
