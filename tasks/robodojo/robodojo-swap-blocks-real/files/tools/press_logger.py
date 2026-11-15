#!/usr/bin/env python3
"""swap blocks: log the button's presses into the trial folder, `press_log.csv`.

Reads the press logger board (`press_button/press_button.ino`) on a serial port: one line per change, "D <board ms>"
when the button goes down, "U <board ms>" when it comes up. Writes one row per change: `t` (Unix time in seconds, the
robot PC's clock, the same clock as `events.jsonl`), `board_ms`, `event` (down | up).

Start it after the robot service has created the trial folder; stop it (Ctrl-C) after the test press that follows the
end of the trial (SOP section 4).
Usage:  python3 press_logger.py <trial folder> [--port /dev/ttyUSB0] [--baud 115200]
Needs: pip install pyserial
"""
import argparse, os, sys, time
import serial


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial"); ap.add_argument("--port", default="/dev/ttyUSB0"); ap.add_argument("--baud", type=int, default=115200)
    a = ap.parse_args()
    if not os.path.isdir(a.trial):
        sys.exit(f"{a.trial} is not a folder: start the robot service first, it creates the trial folder")
    path = os.path.join(a.trial, "press_log.csv")
    new = not os.path.exists(path)
    with serial.Serial(a.port, a.baud, timeout=1) as port, open(path, "a", buffering=1) as f:
        if new:
            f.write("t,board_ms,event\n")
        print(f"logging {a.port} into {path}; press the button once to test", file=sys.stderr)
        try:
            while True:
                line = port.readline().decode("ascii", "replace").strip()
                t = time.time()
                if len(line) < 3 or line[0] not in "DU" or line[1] != " ":
                    continue
                ev = "down" if line[0] == "D" else "up"
                f.write(f"{t:.3f},{line[2:].strip()},{ev}\n")
                print(f"{time.strftime('%H:%M:%S')} {ev}", file=sys.stderr)
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
