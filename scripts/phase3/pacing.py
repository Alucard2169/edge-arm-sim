"""Owner's CPU rule: one job, single thread; pause at Tctl >= 75 C until < 70 C (poll ~1 s); pause on battery < 50%."""
from __future__ import annotations

import glob
import os
import time


def tctl():
    for n in glob.glob("/sys/class/hwmon/hwmon*/name"):
        try:
            if open(n).read().strip() == "k10temp":
                return int(open(os.path.join(os.path.dirname(n), "temp1_input")).read()) / 1000
        except OSError:
            pass
    return None


def battery_low(min_pct=50):
    ac = "/sys/class/power_supply/AC/online"
    if os.path.exists(ac) and open(ac).read().strip() == "1":
        return False
    caps = glob.glob("/sys/class/power_supply/BAT*/capacity")
    return bool(caps) and int(open(caps[0]).read().strip()) < min_pct


def pace(hi=75.0, lo=70.0, poll=1.0, log=None):
    """Returns seconds paused."""
    t0 = time.time()
    t = tctl()
    if t is not None and t >= hi:
        if log:
            log(f"pause: Tctl {t:.0f} C")
        while (tctl() or 0) >= lo:
            time.sleep(poll)
    while battery_low():
        time.sleep(15.0)
    return time.time() - t0
