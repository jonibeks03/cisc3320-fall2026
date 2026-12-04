from allocator import Allocator, show_stats, show_map


def bad(mem, func, *args):
    old = mem.blocks()

    try:
        func(*args)
    except ValueError as e:
        print(e)
    else:
        raise AssertionError("Should fail")

    assert old == mem.blocks()
    mem.check()


# test all 3 policys
for p in ["first", "best", "worst"]:
    print("\nPolicy:", p)

    mem = Allocator()
    mem.set_policy(p)

    mem.alloc("A", 200)
    mem.alloc("B", 300)
    mem.alloc("C", 150)
    mem.alloc("D", 100)

    mem.free("B")
    mem.free("D")

    e = mem.alloc("E", 280)
    f = mem.alloc("F", 100)

    print("E at:", e[0])
    print("F at:", f[0])

    if p == "worst":
        assert e[0] == 650
        assert f[0] == 200
        assert mem.holes == [(300, 200), (930, 70)]
    else:
        assert e[0] == 200
        assert f[0] == 650
        assert mem.holes == [(480, 20), (750, 250)]

    print("G:")
    bad(mem, mem.alloc, "G", 260)

    show_stats(mem)
    show_map(mem)

    # free everything
    for name in list(mem.used):
        mem.free(name)

    assert mem.holes == [(0, 1000)]


print("\nOther tests")

mem = Allocator(100)

mem.alloc("A", 30)
mem.alloc("B", 40)
mem.alloc("C", 30)

assert mem.holes == []

bad(mem, mem.alloc, "D", 101)
bad(mem, mem.alloc, "A", 10)
bad(mem, mem.alloc, "D", 0)
bad(mem, mem.alloc, "D", -5)
bad(mem, mem.free, "X")

mem.free("A")
mem.free("C")

bad(mem, mem.free, "A")

mem.free("B")

assert mem.holes == [(0, 100)]

print("All tests passed")
