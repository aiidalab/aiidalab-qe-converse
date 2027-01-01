"""Workchain integration for the NMR shielding plugin."""

from aiida.plugins import WorkflowFactory

from ..app_common.resources import code_options, require_same_computer, update_structure, validate_settings

NmrConverseWorkChain = WorkflowFactory("qeconverse.nmr_converse")


def get_builder(codes, structure, parameters, **kwargs):
    """Build the NMR workflow from the selected settings and per-code resources."""
    validate_settings(structure, parameters)
    settings = parameters["qeconverse"]
    if not settings["target_atoms"]:
        raise ValueError("Select at least one atom for the NMR calculation.")
    pw = codes["pw_nmr"]
    converse = codes["qeconverse"]
    require_same_computer(pw["code"], converse["code"])

    return NmrConverseWorkChain.get_builder_from_protocol(
        pw_code=pw["code"],
        converse_code=converse["code"],
        structure=structure,
        protocol=parameters["workchain"]["protocol"],
        electronic_type=parameters["workchain"]["electronic_type"],
        pseudo_family=settings["pseudo_family"],
        target_atoms=settings["target_atoms"],
        pw_options=code_options(pw),
        converse_options=code_options(converse),
        pw_parallelization=pw.get("parallelization") or None,
        npool=1,
        **kwargs,
    )


workchain_and_builder = {
    "workchain": NmrConverseWorkChain,
    "get_builder": get_builder,
    "update_inputs": update_structure,
}
