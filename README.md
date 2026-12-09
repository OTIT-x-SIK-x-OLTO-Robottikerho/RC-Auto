# RC-Auto

Robottikerho RC car on a Raspberry Pi 5. Drive the motor from your laptop's keyboard over SSH.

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

```bash
ssh <user>@<pi-address>
cd RC-Auto
uv run python -m logic.drive
```

| Key | Action |
|---|---|
| hold `W` | forward (ramps to 80 % in 1 s) |
| hold `S` | backward |
| release | stops after 0.6 s |
| `Q` / Ctrl+C | quit |

Closing the SSH window also stops the motor. **Test with the wheels off the ground first.**

Try it on a laptop without hardware:

```bash
GPIOZERO_PIN_FACTORY=mock GPIOZERO_MOCK_PIN_CLASS=mockpwmpin uv run python -m logic.drive
```

## 5. Hardware

DFRobot DRI0041 driver + FIT0186 12 V motor. Wiring guide comes later; pin numbers are in
`parts/motor/actuator.py`. Never connect the motor's encoder wires (5 V) straight to the Pi.

## Project layout

```
parts/    one folder per car part (motor, ...)
logic/    connects the parts and runs the drive loop
tests/    tests with mock pins
openspec/ specs, designs and tasks
```

See `CLAUDE.md` for code style and project rules.
