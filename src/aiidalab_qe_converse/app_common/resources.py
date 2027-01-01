"""Translate QE app resource settings into AiiDA CalcJob options."""

from aiida_quantumespresso.data.hubbard_structure import HubbardStructureData

from .sites import validate_site_labels


def code_options(code_details: dict) -> dict:
    """Return CalcJob options for one code's selected resources."""
    return {
        "resources": {
            "num_machines": code_details["nodes"],
            "num_mpiprocs_per_machine": code_details["ntasks_per_node"],
            "num_cores_per_mpiproc": code_details["cpus_per_task"],
        },
        "max_wallclock_seconds": code_details["max_wallclock_seconds"],
    }


def require_same_computer(pw_code, property_code) -> None:
    """Reject codes that cannot share the SCF remote folder."""
    if pw_code is None or property_code is None:
        raise ValueError("Both pw.x and the property code must be selected.")
    if pw_code.computer.uuid != property_code.computer.uuid:
        raise ValueError("pw.x and the property code must run on the same computer.")


def validate_settings(structure, parameters: dict) -> None:
    """Reject app settings that these workflows cannot faithfully apply."""
    validate_site_labels(structure)
    system = parameters["advanced"]["pw"]["parameters"]["SYSTEM"]
    if parameters["workchain"]["spin_type"] != "none" or system.get("lspinorb") or system.get("noncolin"):
        raise ValueError("The Converse and EFG app plugins do not support spin-polarized or spin-orbit calculations.")
    if isinstance(structure, HubbardStructureData):
        raise ValueError("The Converse and EFG app plugins do not support Hubbard structures.")
    if system.get("tot_charge", 0) != 0:
        raise ValueError("The Converse and EFG app plugins do not support charged calculations.")


def update_structure(inputs, ctx) -> None:
    """Use the structure produced by the QE app's optional relaxation."""
    validate_site_labels(ctx.current_structure)
    inputs.structure = ctx.current_structure
