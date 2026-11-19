# aiidalab-qe-converse contributor guide

This package contains only the QE app integration. AiiDA calculations,
parsers, workflows, pseudo data, and the standalone spectrum simulator belong
to the `aiida-qe-converse` backend package.

## Plugin architecture

- `src/aiidalab_qe_converse/app/` implements NMR shielding.
- `src/aiidalab_qe_converse/app_efg/` implements EFG/NQR settings and results.
- `src/aiidalab_qe_converse/app_common/atom_selection.py` contains structure
  and GIPAW pseudo selection shared by both plugins.
- Register each `QeAppPlugin` subclass in the
  `aiidalab_qe.plugins` entry-point group in `pyproject.toml`.
- Keep plugin construction lightweight. Import configuration, resources,
  workchain, and result components lazily in the corresponding feature method.
- `workchain_and_builder` maps app resource-code keys and configuration state
  to the backend's `qeconverse.nmr_converse` and `qeconverse.efg` workflows.
- The front end depends on the backend; shared nuclear, spectrum, and EFG
  calculations should remain in the backend rather than being duplicated.

## Development

Install this package and its backend in a QE app environment, then run:

```shell
pip install -e ".[tests]"
pytest
```

Test plugin registration and the feature-loading paths when changing the
entry points or app components. No test should submit calculations or require
the QE-CONVERSE executables.
