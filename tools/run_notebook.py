#!/usr/bin/env python3
"""Execute one notebook in place, with a per-cell timeout and per-cell timings.

    python3 tools/run_notebook.py notebooks/<name>.ipynb [--timeout 120]

Use this instead of `jupyter nbconvert --to notebook --execute --inplace`, whose
ExecutePreprocessor.timeout defaults to None: one stalled cell then hangs the run forever.
The cap exists to stop a runaway run, not to police slow cells: on a slower machine, raise it.

  --timeout   seconds per cell, default 120.
  WIDGET_CAP  seconds for an `interact(...)` cell, which never reports the kernel idle and so
              always costs its whole allowance. Kept short on purpose.

A cell that genuinely exceeds its cap raises CellTimeoutError and stops the run, which is what
should happen. The widget cell does not raise; it simply eats WIDGET_CAP and the run goes on.
"""
import argparse
import os
import time

import nbformat
from nbclient import NotebookClient

WIDGET_CAP = 15


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('notebook')
    parser.add_argument('--timeout', type=int, default=120, help='seconds per cell (default 120)')
    args = parser.parse_args()

    nb = nbformat.read(args.notebook, as_version=4)
    # Run the kernel in the notebook's own directory, as the standard executor does. Without
    # this the kernel inherits the launching cwd, and the notebooks' '../figures/...' savefig
    # paths escape the repository and land in its parent.
    client = NotebookClient(nb, timeout=args.timeout, kernel_name='python3', record_timing=True,
                            resources={'metadata': {'path': os.path.dirname(os.path.abspath(args.notebook))}})
    with client.setup_kernel():
        start = time.time()
        for i in range(len(nb.cells)):
            cell = nb.cells[i]
            if cell.cell_type != 'code':
                continue
            source = ''.join(cell.source)
            client.timeout = WIDGET_CAP if 'interact(' in source else args.timeout
            cell_start = time.time()
            client.execute_cell(cell, i)
            print(f'cell {i:3d} {cell.id}: {time.time() - cell_start:7.1f} s '
                  f'(total {time.time() - start:7.1f})', flush=True)
    nbformat.write(nb, args.notebook)
    print(f'wrote {args.notebook}', flush=True)


if __name__ == '__main__':
    main()
