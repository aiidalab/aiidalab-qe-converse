"""NMR QE app plugin."""

from aiidalab_qe.plugins import QeAppPlugin


class NmrConversePlugin(QeAppPlugin):
    """NMR shielding plugin backed by QE-CONVERSE."""

    @property
    def outline(self) -> str:
        return "NMR chemical shifts (converse approach)"

    def configuration(self):
        from .configuration.model import NMRConfigurationSettingsModel
        from .configuration.view import NMRConfigurationSettingPanel

        return {
            "panel": NMRConfigurationSettingPanel,
            "model": NMRConfigurationSettingsModel,
        }

    def resources(self):
        from .codes.mvc import NMRResourceSettingsModel, NMRResourcesSettingsPanel

        return {
            "panel": NMRResourcesSettingsPanel,
            "model": NMRResourceSettingsModel,
        }

    def workchain(self):
        from .workchain import workchain_and_builder

        return workchain_and_builder

    def result(self):
        from .results.model import NMRResultsModel
        from .results.view import NMRResultsPanel

        return {
            "panel": NMRResultsPanel,
            "model": NMRResultsModel,
        }
