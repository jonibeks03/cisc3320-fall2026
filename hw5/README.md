HW5 – Memory Allocator simulator

Execution:
Execute the program by typing:
python3 allocator.py
The default size of memory is 1000 bytes.
To alter the size of memory type:
python3 allocator.py --size 2000

Commands:
- alloc A 200 – allocate 200 bytes to block A.
- free A – free block A.
- policy first – set the policy to first-fit.
- policy best – set the policy to best-fit.
- policy worst – set the policy to worst-fit.
- stats – print memory statistics.
- map – print a visualisation of memory.
- exit – exit the program.

Data Structures:
- Free areas of memory are held in a list.
- Allocated blocks are contained in a dictionary.
- Each block has an address and a size.
- A set holds freed block names so that double frees can be identified.

Policies:
- First-fit identifies the first suitable free area.
- Best-fit identifies the smallest suitable free area.
- Worst-fit identifies the biggest suitable free area.
- Within the free list, areas of memory are ordered according to their starting address.
- Should two areas be the same size then the area with the smaller address is chosen.

Splitting and Coalescing:
- Should the allocated block not fully utilise the chosen free area then the leftover section of memory forms a new free area.
- Addresses are analysed to identify adjacent free areas.
- Should there be free areas both before and after a freed block, these areas and the freed block are combined to form one block.

Edge Cases:
- Perfectly sized allocations result in the corresponding free area being completely removed.
- Requests of 0, negative or too large a size are disallowed.
- duplicate names, undefined names, and double frees generate an error message.
- Unsuccessful allocation or free operations do not modify memory.

Invaraiant Checks:
These verify that there is no overlap between memory blocks.
Memory blocks must be positively sized.
All memory blocks must lie within the memory pool.
At all times, the sum of used and free memory should match the original memory size.

Fragmentation:
External fragmentation is given by:
(1 - (largest free area / total free memory)) * 100
Should there be no free memory then the level of fragmentation is 0%.
