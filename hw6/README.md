HW6 - Toy File System

How to run:

Run the program with:
python3 fs_cli.py

If there is no disk image it will create a new one.
It will load a disk image on start if it exists.
On exit it saves the disk image.

Commands:

- mkdir /docs - make a directory
- ls /docs - list directory content
- write /docs/a.txt hello - write/create/overwrite a file
- cat /docs/a.txt - read a file
- rm /docs/a.txt - remove a file
- stat /docs/a.txt - print file info
- fsstat - print file system stats
- save - save disk image
- load - load disk image
- exit - save and exit

File System Structure:

- Disk is represented by a bytearray of 65536 bytes
- There are 256 blocks of 256 bytes each on the disk
- Block 0 is the superblock
- Block 1 is the inode bitmap
- Block 2 is the data bitmap
- Blocks 3-18 are the inode table
- Blocks 19-255 are data blocks
- Everything is contained within the bytearray

Directories and Inodes:

- There are 64 inodes in total in the file system
- An inode takes 64 bytes
- An inode has type, size and block pointers
- An inode has 10 direct pointers and one indirect pointer
- Indirect block can have up to 64 extra pointers
- A directory entry consists of a name and an inode number
- Each directory entry takes 32 bytes
- Maximum length of file names is 28 bytes
- Directories expand if they need more room for entries

Block allocation:

- Uses first fit to find free inodes/blocks (lowest index)
- If a file needs more than 2560 bytes then an indirect block is required.
- Max file size is 18944 bytes.
- When replacing a file old blocks are freed.
- On deletion both blocks and inode are freed.
- Extra blocks allocated to directories stay allocated till the directory is deleted.

Paths:

- Only absolute paths are allowed.
- Path resolution always starts at root.
- Trailing/repeated slashes are ignored.
- Relative paths are not supported.

Errors:

- Error if trying to create a directory that already exists.
- Error if path does not exist or goes through a file.
- Error if trying to delete non empty directory.
- Error if trying to create a file larger than max size.
- Print errors if there are no blocks/inodes left.
- Any failure on the file system leaves the disk unchanged.

Consistency checks:

- Check that allocated blocks correspond to data bitmap.
- Make sure that a block is not allocated twice.
- Check that directory entries point to valid inodes.
- Check that file sizes correspond to number of allocated data blocks.
- Check that all allocated inodes are reachable from root.

Saving/loading:

- Save the file system as a binary disk image.
- On loading check the size and consistency of the disk image.
- Return error if disk image is invalid.

Test the program with:
python3 -B test_fs.py
