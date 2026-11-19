"""EFG QE app plugin."""

from aiidalab_qe.plugins import QeAppPlugin


class EfgPlugin(QeAppPlugin):
    """EFG and NQR quadrupolar parameter plugin."""

    @property
    def outline(self) -> str:
        return "EFG / NQR quadrupolar parameters"

    def configuration(self):
        from .configuration.model import EFGConfigurationSettingsModel
        from .configuration.view import EFGConfigurationSettingPanel

        return {
            "panel": EFGConfigurationSettingPanel,
            "model": EFGConfigurationSettingsModel,
        }

    def resources(self):
        from .codes.mvc import EFGResourceSettingsModel, EFGResourcesSettingsPanel

        return {
            "panel": EFGResourcesSettingsPanel,
            "model": EFGResourceSettingsModel,
        }

    def workchain(self):
        from .workchain import workchain_and_builder

        return workchain_and_builder

    def result(self):
        from .results.model import EFGResultsModel
        from .results.view import EFGResultsPanel

        return {
            "panel": EFGResultsPanel,
            "model": EFGResultsModel,
        }
