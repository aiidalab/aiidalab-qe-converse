# Installation and configuration

Install both packages into the Python environment used by the AiiDAlab QE app:

```shell
pip install aiida-qe-converse aiidalab-qe-converse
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
See the backend's [Merlin code examples](https://github.com/moritzgubler/aiidaConverseNMR/tree/main/examples/codes/merlin);
edit their executable paths and module setup for the actual site.

NMR site selection limits which shielding calculations are run. The EFG
workflow computes the tensor for every atom in one calculation; its selection
only controls which atoms are highlighted in the results.
