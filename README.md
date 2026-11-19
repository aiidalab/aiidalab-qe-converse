# aiidalab-qe-converse

NMR shielding and electric field gradient (EFG/NQR) plugins for the
AiiDAlab Quantum ESPRESSO app. This package provides the UI and app
integration; the AiiDA calculations, parsers, workflows, and bundled GIPAW
pseudopotentials are provided by [`aiida-qe-converse`](https://github.com/moritzgubler/aiidaConverseNMR).

## Features

- **NMR chemical shifts**: choose sites, select a GIPAW pseudo family, configure
  the `pw.x` and `qe-converse.x` codes, and inspect shielding tensors.
- **EFG / NQR**: configure `pw.x` and `qe-efg.x`, inspect tensors and
  quadrupolar parameters, switch isotope or Q/I values, and simulate powder or
  single-crystal spectra from stored tensors.

## Installation

Install the backend and this app plugin into the Python environment used by
the AiiDAlab QE app:

```shell
pip install aiida-qe-converse aiidalab-qe-converse
```

Import the backend's GIPAW pseudopotential families into the active AiiDA
profile with `aiida-qe-converse-setup pseudos`. The QE-CONVERSE executables
must be compiled and registered as AiiDA codes by the user; see the backend's
[code examples](https://github.com/moritzgubler/aiidaConverseNMR/tree/main/examples/codes/merlin).

For development, install this package in editable mode in the QE app
environment and run the test suite:

```shell
pip install -e ".[tests]"
pytest
```

See the [plugin documentation](docs/index.md) for plugin configuration and
resource-code requirements.
