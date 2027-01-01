"""
Configuration model for NMR Converse plugin.

The per-atom selection logic lives in the shared
``app_common.atom_selection.AtomSelectionConfigModel`` (reused by the EFG
plugin); this subclass only sets the plugin identity.
"""
from traitlets import observe

from ...app_common.atom_selection import AtomSelectionConfigModel


class NMRConfigurationSettingsModel(AtomSelectionConfigModel):
    """Model for NMR Converse configuration settings."""

    title = "NMR"
    identifier = "qeconverse"

    @observe("target_atoms")
    def _on_target_atoms_change(self, _):
        self.update_blockers()

    def _check_blockers(self):
        if self.has_structure and not self.target_atoms:
            yield "Select at least one atom for the NMR calculation."
