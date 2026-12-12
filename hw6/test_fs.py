import os
from tempfile import TemporaryDirectory
from toyfs import ToyFS, FSError, MAX


def verify(fs, i, b, f, d):
    s = fs.fsstat()

    assert s['inodes'] == i
    assert s['blocks'] == b
    assert s['files'] == f
    assert s['dirs'] == d
    assert s['free_inodes'] == 64-i
    assert s['free_blocks'] == 237-b

    fs.check()
    print(s)


def fail(fs, msg, func, *args):
    before = bytes(fs.disk)

    try:
        func(*args)
    except FSError as e:
        assert str(e) == msg
        print('Expected error:', e)
    else:
        raise AssertionError('Missing error')

    assert bytes(fs.disk) == before
    fs.check()


def lecture():
    print('\nLecture example')

    fs = ToyFS()
    verify(fs, 1, 1, 0, 1)

    fs.mkdir('/docs')
    fs.check()

    fs.write('/docs/a.txt', b'hello')
    fs.check()

    fs.write('/notes.txt', b'a'*600)
    fs.check()

    s = fs.stat('/notes.txt')

    assert s['inode'] == 3
    assert s['blocks'] == [22, 23, 24]
    assert fs.read('/docs/a.txt') == b'hello'
    assert fs.ls('/') == [('docs/', 0), ('notes.txt', 600)]
    assert fs.ls('/docs') == [('a.txt', 5)]

    verify(fs, 4, 6, 2, 2)

    fail(fs, 'exists', fs.mkdir, '/docs')
    fail(fs, 'directory not empty', fs.rm, '/docs')
    fail(fs, 'not found', fs.read, '/missing')
    fail(fs, 'not found', fs.mkdir, '/missing/a')
    fail(fs, 'not a directory', fs.mkdir, '/notes.txt/a')

    fs.rm('/docs/a.txt')
    verify(fs, 3, 5, 1, 2)

    fs.write('/big.bin', b'b'*3000)

    s = fs.stat('/big.bin')

    assert s['inode'] == 2
    assert s['blocks'][0] == 21
    assert s['total'] == 13

    verify(fs, 4, 18, 2, 2)


def exercise():
    print('\nLecture exercise')

    fs = ToyFS()

    fs.mkdir('/a')
    fs.check()

    fs.write('/a/x', b'x'*300)
    fs.check()

    fs.write('/y', b'y'*2600)

    s = fs.stat('/y')

    assert s['blocks'] == list(range(23, 34))
    assert s['indirect'] == 34

    verify(fs, 4, 16, 2, 2)


def boundaries():
    print('\nBoundary sizes')

    fs = ToyFS()

    sizes = [
        (0, 0),
        (256, 1),
        (257, 2),
        (2560, 10),
        (2561, 12),
        (18944, 75)
    ]

    for size, total in sizes:
        data = b'x'*size

        fs.write('/test', data)

        assert fs.read('/test') == data
        assert fs.stat('/test')['total'] == total

        fs.check()
        print(size, 'bytes:', total, 'blocks')

    fail(fs, 'file too large', fs.write,
         '/test', b'x'*(MAX+1))

    fs.rm('/test')
    verify(fs, 1, 1, 0, 1)


def growth():
    print('\nDirectory growth')

    fs = ToyFS()

    for i in range(9):
        fs.write('/f'+str(i), b'a')
        fs.check()

    assert fs.stat('/')['total'] == 2
    verify(fs, 10, 11, 9, 1)


def disk_full():
    print('\nDisk full')

    fs = ToyFS()

    for i in range(3):
        fs.write('/big'+str(i), b'x'*MAX)
        fs.check()

    fail(fs, 'disk full', fs.write,
         '/extra', b'x'*MAX)

    fs.write('/small', b'a')
    fs.check()

    fail(fs, 'disk full', fs.write,
         '/small', b'x'*MAX)

    assert fs.read('/small') == b'a'

    fs.rm('/small')
    fs.check()

    fs.write('/fill', b'x'*2560)
    fs.check()

    fs.write('/last', b'x'*256)
    fs.check()

    assert fs.fsstat()['free_blocks'] == 0

    fail(fs, 'disk full', fs.write, '/extra', b'a')

    fs.rm('/last')
    fs.check()

    fs.write('/extra', b'a')
    fs.check()

    fs.rm('/extra')
    fs.check()

    fs.rm('/fill')
    fs.check()

    for i in range(3):
        fs.rm('/big'+str(i))
        fs.check()

    verify(fs, 1, 1, 0, 1)


def inode_limit():
    print('\nInode limit')

    fs = ToyFS()

    for i in range(63):
        fs.write('/f'+str(i), b'')
        fs.check()

    fail(fs, 'no free inodes', fs.write, '/extra', b'')

    fs.rm('/f0')
    fs.check()

    fs.write('/extra', b'hello')

    assert fs.stat('/extra')['inode'] == 1
    fs.check()

    print('Inode reuse passed')


def reuse():
    print('\nBlock reuse')

    fs = ToyFS()

    for i in range(20):
        fs.write('/file', b'a'*3000)
        fs.check()

        fs.rm('/file')
        fs.check()

    verify(fs, 1, 1, 0, 1)


def persistence():
    print('\nSave and load')

    fs = ToyFS()

    fs.mkdir('/docs')
    fs.check()

    fs.write('/docs/a.txt', b'hello')
    fs.check()

    fs.write('/large', b'x'*3000)
    fs.check()

    with TemporaryDirectory() as tmp:
        img = os.path.join(tmp, 'test.img')

        fs.save(img)
        other = ToyFS(img)

        assert other.disk == fs.disk
        assert other.fsstat() == fs.fsstat()
        assert other.read('/docs/a.txt') == b'hello'
        assert other.read('/large') == b'x'*3000

        other.check()

        with open(img, 'wb') as f:
            f.write(b'bad')

        fail(other, 'bad image size', other.load, img)

    print('Save and load passed')


def main():
    lecture()
    exercise()
    boundaries()
    growth()
    disk_full()
    inode_limit()
    reuse()
    persistence()

    print('\nAll tests passed')


if __name__ == '__main__':
    main()
