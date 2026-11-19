"""Tests for the public QE app plugin contract."""

import pytest
from aiidalab_qe.plugins import QeAppPlugin

from aiidalab_qe_converse.app import NmrConversePlugin
from aiidalab_qe_converse.app_efg import EfgPlugin


@pytest.mark.parametrize(
    ("plugin_class", "outline"),
    [
        (NmrConversePlugin, "NMR chemical shifts (converse approach)"),
        (EfgPlugin, "EFG / NQR quadrupolar parameters"),
    ],
)
def test_plugin_classes_implement_qe_app_plugin(plugin_class, outline):
    plugin = plugin_class()

    assert isinstance(plugin, QeAppPlugin)
    assert plugin.outline == outline
    assert plugin.load_feature("configuration") is not None
    assert plugin.load_feature("resources") is not None
    assert plugin.load_feature("workchain") is not None
    assert plugin.load_feature("result") is not None


def test_plugin_entry_points_are_registered():
    from importlib.metadata import entry_points

    registered = {
        entry_point.name: entry_point.value
        for entry_point in entry_points(group="aiidalab_qe.plugins")
        if entry_point.value.startswith("aiidalab_qe_converse.")
    }

    assert registered == {
        "qeconverse": "aiidalab_qe_converse.app:NmrConversePlugin",
        "qeefg": "aiidalab_qe_converse.app_efg:EfgPlugin",
    }
