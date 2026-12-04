HW5 - Memory Allocator Simulator

How to Run

- Run the program using:

  python3 allocator.py

- The default memory pool size is 1000 bytes.
- To change the pool size, use:

  python3 allocator.py --size 2000

Available Commands

- alloc A 200  - Allocate 200 bytes to block A.
- free A       - Free block A.
- policy first - Switch to first-fit.
- policy best  - Switch to best-fit.
- policy worst - Switch to worst-fit.
- stats        - Display memory statistics.
- map          - Display the memory layout.
- exit         - Close the program.

Data Structures

- A list stores free memory holes.
- A dictionary stores allocated blocks.
- Each block contains a starting address and size.
- A set tracks freed names to detect double frees.

Allocation Policies

- First-fit selects the first hole with enough space.
- Best-fit selects the smallest hole that fits.
- Worst-fit selects the largest hole that fits.
- The free list is sorted by starting address.
- If two holes have the same size, the one with
  the lower address is selected.

Splitting and Coalescing

- When an allocation is smaller than the selected
  hole, the remaining space becomes a free hole.
- Starting and ending addresses are compared to
  find neighboring free blocks.
- If a freed block has free holes on both sides,
  all three blocks are merged into one.

Edge Cases

- An exact-fit allocation removes the entire hole.
- Zero, negative and oversized requests are rejected.
- Duplicate names, unknown names and double frees
  return an error.
- Failed requests leave the memory pool unchanged.

Invariant Checks

- Assertions ensure that memory blocks do not overlap.
- Every block must have a positive size.
- All blocks must remain within the memory pool.
- Used memory plus free memory must always equal
  the original pool size.

Fragmentation

- External fragmentation is calculated using:

  (1 - largest hole / total free memory) * 100

- If no free memory remains, fragmentation is 0%.
