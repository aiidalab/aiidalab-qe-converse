# Follow-up for the React QE feature

- The workflows use their own SCF parameters and GIPAW families rather than
  the QE app's advanced settings. Define which advanced options are supported
  and propagate them without changing required GIPAW scientific assumptions.
- The legacy integration rejects spin-polarized, spin-orbit, Hubbard, and
  charged calculations. Implement these only when the workflows can represent
  them faithfully; magnetic moments and QE starting magnetizations differ.
- The NMR legacy UI uses one converse k-point pool to remain valid for any
  selected MPI allocation. Consider exposing a validated per-code pool.
- Workflow output keys concatenate kind names and one-based site indices.
  Tagged kinds can produce duplicate keys and overwrite results. The legacy
  app rejects those structures; the output contract needs unambiguous site
  identifiers before the React feature can support them.
- Preserve the standalone simulator independently of either QE app UI.
  Reuse the backend's numerical spectrum routines and implement the React
  visualization independently.
