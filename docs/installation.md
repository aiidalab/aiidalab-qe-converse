# Installation and configuration

Install the app plugin into the Python environment used by the AiiDAlab QE
app. The current development dependency installs the backend from its
`standardize` branch:

```shell
pip install aiidalab-qe-converse
```

Then import the backend's `gipaw_PBE` or `gipaw_PBEsol` pseudo family into the
active AiiDA profile:

```shell
aiida-qe-converse-setup pseudos
```

The app exposes separate resource-code settings for NMR and EFG:

| Feature | Required codes |
| --- | --- |
| NMR chemical shifts | `pw.x` (`quantumespresso.pw`) and `qe-converse.x` (`qeconverse`) |
| EFG / NQR | `pw.x` (`quantumespresso.pw`) and `qe-efg.x` (`qeefg`) |

Users compile and register the external executables for the target computer.
For each property, its `pw.x` and property code must be on the same computer.
Resource selections are applied independently to each code.
See the backend's [Merlin code examples](https://github.com/moritzgubler/aiidaConverseNMR/tree/main/examples/codes/merlin);
edit their executable paths and module setup for the actual site.

NMR site selection limits which shielding calculations are run. The EFG
workflow computes the tensor for every atom in one calculation. Both workflows
use their own SCF protocol and GIPAW pseudo family, not the app's advanced SCF
settings. Spin-polarized, spin-orbit, Hubbard, and charged calculations are not
supported by this integration. Structures whose kind names produce duplicate
workflow output labels are rejected.
