import argparse
import copy
from collections import deque


class Proc:
    def __init__(self, pid, arr, brst, pri=0):
        self.pid = pid
        self.arr = arr
        self.brst = brst
        self.left = brst
        self.pri = pri
        self.strt = None
        self.done = None


# read the work load file
def readfile(name):
    procs = []

    file = open(name, "r")

    for line in file:
        line = line.strip()

        if line == "" or line[0] == "#":
            continue

        x = line.split(",")

        p = Proc(
            x[0],
            int(x[1]),
            int(x[2]),
            int(x[3])
        )

        procs.append(p)

    file.close()

    return procs


# first come first serve
def fcfs(procs, q=None):
    time = 0

    procs.sort(key=lambda x: x.arr)

    for p in procs:

        if time < p.arr:
            time = p.arr

        p.strt = time

        time = time + p.brst

        p.done = time
        p.left = 0


# shortest job first
def sjf(procs, q=None):
    time = 0
    fin = 0

    while fin < len(procs):

        ready = []

        for p in procs:
            if p.arr <= time and p.left > 0:
                ready.append(p)

        if len(ready) == 0:
            time = time + 1
            continue

        # find shortest burst
        small = ready[0]

        for p in ready:
            if p.brst < small.brst:
                small = p

        small.strt = time

        time = time + small.brst

        small.done = time
        small.left = 0

        fin = fin + 1


# round robin
def rr(procs, q=4):
    time = 0
    line = deque()
    added = []

    while True:

        for p in procs:
            if p.arr <= time and p not in added:
                line.append(p)
                added.append(p)

        if len(line) == 0:

            if len(added) == len(procs):
                break

            time = time + 1
            continue

        p = line.popleft()

        if p.strt is None:
            p.strt = time

        if p.left < q:
            run = p.left
        else:
            run = q

        time = time + run
        p.left = p.left - run

        # add new process that arived
        for x in procs:
            if x.arr <= time and x not in added:
                line.append(x)
                added.append(x)

        if p.left > 0:
            line.append(p)

        else:
            p.done = time


# priority schedular
def priority(procs, q=None):
    time = 0
    fin = 0

    while fin < len(procs):

        ready = []

        for p in procs:
            if p.arr <= time and p.left > 0:
                ready.append(p)

        if len(ready) == 0:
            time = time + 1
            continue

        best = ready[0]
        bestnum = best.pri - ((time - best.arr) // 5)

        for p in ready:

            # smaller num is higher priority
            wait = time - p.arr
            aging = wait // 5
            num = p.pri - aging

            if num < bestnum:
                best = p
                bestnum = num

        best.strt = time

        time = time + best.brst

        best.done = time
        best.left = 0

        fin = fin + 1


# multi level feed back queue
def mlfq(procs, q=None):
    time = 0
    fin = 0

    q0 = deque()
    q1 = deque()
    q2 = deque()

    added = []

    boost = 50

    while fin < len(procs):

        for p in procs:
            if p.arr <= time and p not in added:
                q0.append(p)
                added.append(p)

        # boost process back to q0
        if time >= boost:

            while len(q1) > 0:
                q0.append(q1.popleft())

            while len(q2) > 0:
                q0.append(q2.popleft())

            boost = boost + 50

        if len(q0) > 0:
            p = q0.popleft()
            qt = 4
            lvl = 0

        elif len(q1) > 0:
            p = q1.popleft()
            qt = 8
            lvl = 1

        elif len(q2) > 0:
            p = q2.popleft()
            qt = 16
            lvl = 2

        else:
            time = time + 1
            continue

        if p.strt is None:
            p.strt = time

        if p.left < qt:
            run = p.left
        else:
            run = qt

        time = time + run
        p.left = p.left - run

        for x in procs:
            if x.arr <= time and x not in added:
                q0.append(x)
                added.append(x)

        if p.left == 0:

            p.done = time
            fin = fin + 1

        else:

            if lvl == 0:
                q1.append(p)

            else:
                q2.append(p)


# get wait, turn around, responce
def metrics(procs):
    data = []

    for p in procs:

        turn = p.done - p.arr
        wait = turn - p.brst
        resp = p.strt - p.arr

        data.append([
            p.pid,
            p.arr,
            p.brst,
            p.strt,
            p.done,
            wait,
            turn,
            resp
        ])

    return data


def show(procs):
    data = metrics(procs)

    print()
    print("PID Arr Burst Start End Wait Turn Resp")

    for x in data:
        print(
            x[0],
            x[1],
            x[2],
            x[3],
            x[4],
            x[5],
            x[6],
            x[7]
        )

    wait = 0
    turn = 0
    resp = 0

    for x in data:
        wait = wait + x[5]
        turn = turn + x[6]
        resp = resp + x[7]

    num = len(data)

    print()
    print("Avarage wait:", round(wait / num, 2))
    print("Avarage turn:", round(turn / num, 2))
    print("Avarage resp:", round(resp / num, 2))


def run(name, old, q):
    procs = copy.deepcopy(old)

    if name == "fcfs":
        fcfs(procs, q)

    elif name == "sjf":
        sjf(procs, q)

    elif name == "rr":
        rr(procs, q)

    elif name == "priority":
        priority(procs, q)

    elif name == "mlfq":
        mlfq(procs, q)

    return procs


def avg(procs):
    data = metrics(procs)

    w = 0
    t = 0
    r = 0

    for x in data:
        w = w + x[5]
        t = t + x[6]
        r = r + x[7]

    n = len(data)

    return w / n, t / n, r / n


def compare(old, q):
    algos = [
        "fcfs",
        "sjf",
        "rr",
        "priority",
        "mlfq"
    ]

    print()
    print("Algo  Wait  Turn  Resp")

    for name in algos:

        test = run(name, old, q)

        w, t, r = avg(test)

        print(
            name,
            round(w, 2),
            round(t, 2),
            round(r, 2)
        )


def main():
    par = argparse.ArgumentParser()

    par.add_argument("--workload", required=True)

    par.add_argument(
        "--algo",
        choices=[
            "fcfs",
            "sjf",
            "rr",
            "priority",
            "mlfq"
        ]
    )

    par.add_argument(
        "--quantum",
        type=int,
        default=4
    )

    par.add_argument(
        "--compare",
        action="store_true"
    )

    args = par.parse_args()

    procs = readfile(args.workload)

    if args.compare:
        compare(procs, args.quantum)

    elif args.algo:

        result = run(
            args.algo,
            procs,
            args.quantum
        )

        show(result)

    else:
        print("Pick a algo")


main()
