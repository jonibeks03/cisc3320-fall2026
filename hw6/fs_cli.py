import os
import shlex
import argparse
from toyfs import ToyFS, FSError


def show(data):
    for key in data:
        print(key + ':', data[key])


def run(fs, cmd, img):
    c = cmd[0]
    n = len(cmd)

    if c == 'fsstat' and n == 1:
        show(fs.fsstat())

    elif c == 'mkdir' and n == 2:
        fs.mkdir(cmd[1])
        print('Created', cmd[1])

    elif c == 'ls' and n == 2:
        for name, size in fs.ls(cmd[1]):
            print(name, size)

    elif c == 'write' and n >= 3:
        txt = ' '.join(cmd[2:])
        size = fs.write(cmd[1], txt.encode())
        print('Wrote', size, 'bytes')

    elif c == 'cat' and n == 2:
        data = fs.read(cmd[1])
        print(data.decode(errors='replace'))

    elif c == 'rm' and n == 2:
        fs.rm(cmd[1])
        print('Deleted', cmd[1])

    elif c == 'stat' and n == 2:
        show(fs.stat(cmd[1]))

    elif c == 'save' and n <= 2:
        file = img if n == 1 else cmd[1]
        fs.save(file)
        print('Saved')

    elif c == 'load' and n <= 2:
        file = img if n == 1 else cmd[1]
        fs.load(file)
        print('Loaded')

    else:
        print('Bad command')


def main():
    par = argparse.ArgumentParser()
    par.add_argument('--image', default='disk.img')
    img = par.parse_args().image

    fs = ToyFS()

    # load old disk if it exists
    if os.path.exists(img):
        try:
            fs.load(img)

        except (FSError, OSError) as e:
            print(e)

            ans = input('Make new disk? (y/n): ')

            if ans.lower() != 'y':
                return

            fs.mkfs()

    print('Toy File System')
    print('mkdir, ls, write, cat, rm, stat')
    print('fsstat, save, load, exit')

    while True:
        try:
            line = input('fs> ')
            cmd = shlex.split(line)

            if not cmd:
                continue

            if cmd == ['exit']:
                fs.save(img)
                print('Saved')
                break

            run(fs, cmd, img)

        except (FSError, OSError, ValueError) as e:
            print('Error:', e)

        except (EOFError, KeyboardInterrupt):
            try:
                fs.save(img)
                print('\nSaved')
            except OSError as e:
                print('Save failed:', e)

            break


if __name__ == '__main__':
    main()
