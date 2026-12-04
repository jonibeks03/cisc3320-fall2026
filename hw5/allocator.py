import argparse


class Allocator:
    def __init__(self, size=1000):
        if size <= 0:
            raise ValueError("Bad size")

        self.size = size
        self.holes = [(0, size)]
        self.used = {}
        self.freed = set()
        self.policy = "first"

    def set_policy(self, name):
        if name not in ["first", "best", "worst"]:
            raise ValueError("Bad policy")

        self.policy = name
        self.check()
        return name + "-fit"

    # find a hole that fits
    def find(self, n):
        fit = None

        for h in self.holes:
            if h[1] < n:
                continue

            if fit is None:
                fit = h

            elif self.policy == "best":
                if h[1] < fit[1]:
                    fit = h

            elif self.policy == "worst":
                if h[1] > fit[1]:
                    fit = h

            if self.policy == "first":
                break

        return fit

    # give memory to a block
    def alloc(self, name, n):
        if name in self.used:
            raise ValueError("Name taken")

        if n <= 0:
            raise ValueError("Bad size")

        h = self.find(n)

        if h is None:
            raise ValueError("Not enough space")

        a, b = h
        self.holes.remove(h)

        if b > n:
            self.holes.append((a + n, b - n))

        self.holes.sort()
        self.used[name] = (a, n)
        self.freed.discard(name)

        self.check()
        return a, a + n

    # merge holes next to each other
    def merge(self):
        self.holes.sort()
        new = []

        for a, n in self.holes:
            if new and new[-1][0] + new[-1][1] == a:
                b, old = new.pop()
                new.append((b, old + n))
            else:
                new.append((a, n))

        self.holes = new

    def free(self, name):
        if name not in self.used:
            if name in self.freed:
                raise ValueError("Already freed")

            raise ValueError("Name not found")

        a, n = self.used.pop(name)

        self.freed.add(name)
        self.holes.append((a, n))
        self.merge()
        self.check()

        for b, s in self.holes:
            if b <= a < b + s:
                return b, b + s

    # get free space and frag
    def stats(self):
        free = 0
        big = 0

        for a, n in self.holes:
            free += n

            if n > big:
                big = n

        frag = 0

        if free > 0:
            frag = (1 - big / free) * 100

        used = self.size - free

        return used, free, big, len(self.holes), frag

    def blocks(self):
        data = []

        for name in self.used:
            a, n = self.used[name]
            data.append((a, n, name))

        for a, n in self.holes:
            data.append((a, n, "free"))

        data.sort()
        return data

    # make sure blocks dont overlap
    def check(self):
        end = 0

        for a, n, name in self.blocks():
            assert a == end
            assert n > 0
            end = a + n

        assert end == self.size

        total = 0

        for a, n in self.used.values():
            total += n

        for a, n in self.holes:
            total += n

        assert total == self.size


def show_stats(mem):
    used, free, big, holes, frag = mem.stats()

    print("Pool:", mem.size)
    print("Used:", used)
    print("Free:", free)
    print("Holes:", holes)
    print("Biggest hole:", big)
    print("Frag:", round(frag, 2), "%")
    print("Free list:", mem.holes)


def show_map(mem):
    for a, n, name in mem.blocks():
        print(f"[{a}-{a+n})", name, n, "bytes")


def main():
    par = argparse.ArgumentParser()
    par.add_argument("--size", type=int, default=1000)
    args = par.parse_args()

    if args.size <= 0:
        print("Bad pool size")
        return

    mem = Allocator(args.size)

    print("alloc, free, stats, map, policy, exit")

    while True:
        try:
            cmd = input("alloc> ").split()

            if not cmd:
                continue

            if cmd[0] == "alloc" and len(cmd) == 3:
                a, b = mem.alloc(cmd[1], int(cmd[2]))
                print(cmd[1], "at", a, "-", b)

            elif cmd[0] == "free" and len(cmd) == 2:
                a, b = mem.free(cmd[1])
                print("Freed", cmd[1])
                print("Hole:", a, "-", b)

            elif cmd[0] == "stats" and len(cmd) == 1:
                show_stats(mem)

            elif cmd[0] == "map" and len(cmd) == 1:
                show_map(mem)

            elif cmd[0] == "policy" and len(cmd) == 2:
                print(mem.set_policy(cmd[1]))

            elif cmd[0] == "exit":
                break

            else:
                print("Bad command")

        except ValueError as e:
            print("Error:", e)

        except (EOFError, KeyboardInterrupt):
            break


if __name__ == "__main__":
    main()
