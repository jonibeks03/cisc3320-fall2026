import struct

BS = 256
NB = 256
NI = 64
IS = 64
START = 19
MAX = 74 * BS
SUPER = (BS, NB, NI, 1, 2, 3, START)


class FSError(Exception):
    pass


class ToyFS:
    def __init__(self, image_path=None):
        self.mkfs()
        if image_path is not None:
            self.load(image_path)

    def mkfs(self):
        self.disk = bytearray(BS * NB)
        struct.pack_into('<7I', self.disk, 0, *SUPER)

        for b in range(START):
            self.bit(2, b, 1)

        self.bit(1, 0, 1)
        self.put(0, 2, 0, [self.alloc_block()])

    def bit(self, table, n, val=None):
        pos = table * BS + n // 8
        mask = 1 << (n % 8)

        if val == 1:
            self.disk[pos] |= mask
        elif val == 0:
            self.disk[pos] &= ~mask

        return bool(self.disk[pos] & mask)

    def alloc_inode(self):
        for n in range(NI):
            if not self.bit(1, n):
                self.bit(1, n, 1)
                return n

        raise FSError('no free inodes')

    def alloc_block(self):
        for b in range(START, NB):
            if not self.bit(2, b):
                self.bit(2, b, 1)
                self.disk[b*BS:(b+1)*BS] = bytes(BS)
                return b

        raise FSError('disk full')

    def get(self, n):
        return struct.unpack_from(
            '<BI10II', self.disk, 3*BS + n*IS
        )

    def put(self, n, kind, size, blocks, ind=0):
        direct = blocks[:10]
        direct = direct + [0] * (10 - len(direct))

        struct.pack_into(
            '<BI10II', self.disk, 3*BS + n*IS,
            kind, size, *direct, ind
        )

    def blocks(self, n):
        info = self.get(n)
        out = [b for b in info[2:12] if b]

        if info[12]:
            out += [
                b for b in struct.unpack_from(
                    '<64I', self.disk, info[12]*BS
                ) if b
            ]

        return out

    def free_data(self, n):
        for b in self.blocks(n):
            self.bit(2, b, 0)

        ind = self.get(n)[12]

        if ind:
            self.bit(2, ind, 0)

    def entries(self, n):
        if self.get(n)[0] != 2:
            raise FSError('not a directory')

        out = []

        for b in self.blocks(n):
            for pos in range(b*BS, (b+1)*BS, 32):
                name, child = struct.unpack_from(
                    '<28sI', self.disk, pos
                )

                if name.strip(b'\0'):
                    out.append(
                        (name.rstrip(b'\0').decode(), child, pos)
                    )

        return out

    def parts(self, path):
        if not path.startswith('/'):
            raise FSError('use absolute path')

        parts = [p for p in path.split('/') if p]

        for p in parts:
            if p in ('.', '..') or '\0' in p or len(p.encode()) > 28:
                raise FSError('bad name')

        return parts

    def find(self, n, name):
        for s, child, pos in self.entries(n):
            if s == name:
                return child, pos

        return None, None

    def walk(self, parts):
        n = 0

        for name in parts:
            n, pos = self.find(n, name)

            if n is None:
                raise FSError('not found')

        return n

    def lookup(self, path):
        return self.walk(self.parts(path))

    def parent(self, path):
        parts = self.parts(path)

        if not parts:
            raise FSError('cannot change root')

        return self.walk(parts[:-1]), parts[-1]

    def add(self, n, name, child):
        blocks = self.blocks(n)

        for b in blocks:
            for pos in range(b*BS, (b+1)*BS, 32):
                if self.disk[pos:pos+28] == bytes(28):
                    struct.pack_into(
                        '<28sI', self.disk, pos,
                        name.encode(), child
                    )
                    return

        if len(blocks) == 10:
            raise FSError('directory full')

        b = self.alloc_block()
        blocks.append(b)
        self.put(n, 2, 0, blocks)

        struct.pack_into(
            '<28sI', self.disk, b*BS,
            name.encode(), child
        )

    def mkdir(self, path):
        p, name = self.parent(path)
        n, pos = self.find(p, name)

        if n is not None:
            raise FSError('exists')

        old = self.disk[:]

        try:
            n = self.alloc_inode()
            b = self.alloc_block()
            self.put(n, 2, 0, [b])
            self.add(p, name, n)

        except FSError:
            self.disk[:] = old
            raise

        return n

    def write(self, path, data):
        if len(data) > MAX:
            raise FSError('file too large')

        p, name = self.parent(path)
        n, pos = self.find(p, name)

        if n is not None and self.get(n)[0] != 1:
            raise FSError('not a file')

        old = self.disk[:]

        try:
            new = n is None

            if new:
                n = self.alloc_inode()
            else:
                self.free_data(n)

            blocks = []

            for i in range(0, len(data), BS):
                b = self.alloc_block()
                part = data[i:i+BS]
                self.disk[b*BS:b*BS+len(part)] = part
                blocks.append(b)

            ind = 0

            if len(blocks) > 10:
                ind = self.alloc_block()
                extra = blocks[10:]

                struct.pack_into(
                    '<64I', self.disk, ind*BS,
                    *(extra + [0]*(64-len(extra)))
                )

            self.put(n, 1, len(data), blocks, ind)

            if new:
                self.add(p, name, n)

        except FSError:
            self.disk[:] = old
            raise

        return len(data)

    def read(self, path):
        n = self.lookup(path)
        kind, size = self.get(n)[:2]

        if kind != 1:
            raise FSError('not a file')

        data = bytearray()

        for b in self.blocks(n):
            data.extend(self.disk[b*BS:(b+1)*BS])

        return bytes(data[:size])

    def rm(self, path):
        p, name = self.parent(path)
        n, pos = self.find(p, name)

        if n is None:
            raise FSError('not found')

        if self.get(n)[0] == 2 and self.entries(n):
            raise FSError('directory not empty')

        self.free_data(n)
        self.bit(1, n, 0)

        off = 3*BS + n*IS

        self.disk[off:off+IS] = bytes(IS)
        self.disk[pos:pos+32] = bytes(32)

    def ls(self, path):
        out = []

        for name, n, pos in self.entries(self.lookup(path)):
            kind, size = self.get(n)[:2]

            if kind == 2:
                name += '/'

            out.append((name, size))

        return out

    def stat(self, path):
        n = self.lookup(path)
        info = self.get(n)
        blocks = self.blocks(n)

        return {
            'inode': n,
            'type': 'dir' if info[0] == 2 else 'file',
            'size': info[1],
            'blocks': blocks,
            'indirect': info[12],
            'total': len(blocks) + bool(info[12])
        }

    def fsstat(self):
        files = dirs = used = 0

        for n in range(NI):
            if self.bit(1, n):
                if self.get(n)[0] == 1:
                    files += 1
                else:
                    dirs += 1

        for b in range(START, NB):
            if self.bit(2, b):
                used += 1

        return {
            'inodes': files + dirs,
            'free_inodes': NI-files-dirs,
            'blocks': used,
            'free_blocks': NB-START-used,
            'files': files,
            'dirs': dirs
        }

    def check(self):
        assert len(self.disk) == NB * BS
        assert struct.unpack_from('<7I', self.disk, 0) == SUPER

        used = set(range(START))
        refs = set()
        nodes = set()

        assert self.bit(1, 0) and self.get(0)[0] == 2

        for n in range(NI):
            if not self.bit(1, n):
                continue

            nodes.add(n)
            info = self.get(n)
            kind, size = info[:2]

            assert kind in (1, 2)

            blocks = self.blocks(n)

            if kind == 1:
                assert size <= MAX
                assert len(blocks) == (size+BS-1)//BS
                assert bool(info[12]) == (len(blocks) > 10)
            else:
                assert size == 0
                assert 1 <= len(blocks) <= 10
                assert not info[12]

            if info[12]:
                blocks.append(info[12])

            for b in blocks:
                assert START <= b < NB
                assert b not in used
                used.add(b)

            if kind == 2:
                names = set()

                for name, child, pos in self.entries(n):
                    assert name not in names
                    assert child not in refs
                    assert 0 < child < NI
                    assert self.bit(1, child)

                    names.add(name)
                    refs.add(child)

        assert refs == nodes - {0}

        seen = {0}
        todo = [0]

        while todo:
            n = todo.pop()

            if self.get(n)[0] == 2:
                for name, child, pos in self.entries(n):
                    assert child not in seen
                    seen.add(child)
                    todo.append(child)

        assert seen == nodes

        assert used == {
            b for b in range(NB) if self.bit(2, b)
        }

        return True

    def save(self, image_path='disk.img'):
        with open(image_path, 'wb') as f:
            f.write(self.disk)

    def load(self, image_path='disk.img'):
        with open(image_path, 'rb') as f:
            data = f.read()

        if len(data) != BS * NB:
            raise FSError('bad image size')

        old = self.disk
        self.disk = bytearray(data)

        try:
            self.check()

        except (AssertionError, struct.error, ValueError):
            self.disk = old
            raise FSError('bad image')
