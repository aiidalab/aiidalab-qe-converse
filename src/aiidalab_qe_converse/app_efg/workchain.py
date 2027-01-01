"""Workchain integration for the EFG plugin."""

from aiida.plugins import WorkflowFactory

from ..app_common.resources import code_options, require_same_computer, update_structure, validate_settings

EfgWorkChain = WorkflowFactory("qeconverse.efg")


def get_builder(codes, structure, parameters, **kwargs):
    """Build the EFG workflow from the selected settings and per-code resources."""
    validate_settings(structure, parameters)
    settings = parameters["qeefg"]
    pw = codes["pw_efg"]
    efg = codes["qeefg"]
    require_same_computer(pw["code"], efg["code"])

    return EfgWorkChain.get_builder_from_protocol(
        pw_code=pw["code"],
        efg_code=efg["code"],
        structure=structure,
        protocol=parameters["workchain"]["protocol"],
        electronic_type=parameters["workchain"]["electronic_type"],
        pseudo_family=settings["pseudo_family"],
        target_atoms=settings.get("target_atoms"),
        nuclear_data=settings["nuclear_data"] or None,
        pw_options=code_options(pw),
        efg_options=code_options(efg),
        pw_parallelization=pw.get("parallelization") or None,
        **kwargs,
    )


workchain_and_builder = {
    "workchain": EfgWorkChain,
    "get_builder": get_builder,
    "update_inputs": update_structure,
}
