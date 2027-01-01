"""Tests for the QE app to Converse workflow boundary."""

import json
from types import SimpleNamespace

import pytest
from aiida import orm

pytest_plugins = ["aiida.tools.pytest_fixtures"]


@pytest.fixture
def inputs(aiida_code_installed, monkeypatch):
    from aiida_qe_converse.workflows import common

    monkeypatch.setattr(common, "lookup_pseudos", lambda structure, family: {})
    structure = orm.StructureData(cell=[[4, 0, 0], [0, 4, 0], [0, 0, 4]])
    structure.append_atom(position=(0, 0, 0), symbols="O", name="O1")
    structure.store()
    pw = aiida_code_installed(default_calc_job_plugin="quantumespresso.pw", with_mpi=True)
    converse = aiida_code_installed(default_calc_job_plugin="qeconverse", with_mpi=True)
    efg = aiida_code_installed(default_calc_job_plugin="qeefg", with_mpi=False)
    parameters = {
        "workchain": {"protocol": "balanced", "electronic_type": "insulator", "spin_type": "none"},
        "advanced": {"pw": {"parameters": {"SYSTEM": {"tot_charge": 0}}}},
        "qeconverse": {"target_atoms": [0], "pseudo_family": "gipaw_PBE"},
        "qeefg": {"pseudo_family": "gipaw_PBEsol", "nuclear_data": {"O": {"Q": -2.558, "I": 2.5}}},
    }

    def resources(code, nodes, tasks, cpus, wallclock, parallelization=None):
        return {
            "code": code,
            "nodes": nodes,
            "ntasks_per_node": tasks,
            "cpus_per_task": cpus,
            "max_wallclock_seconds": wallclock,
            "parallelization": parallelization or {},
        }

    codes = {
        "pw_nmr": resources(pw, 2, 4, 2, 4000, {"npool": 2}),
        "qeconverse": resources(converse, 1, 3, 1, 5000),
        "pw_efg": resources(pw, 3, 4, 2, 6000, {"npool": 4}),
        "qeefg": resources(efg, 1, 1, 1, 7000),
    }
    return structure, parameters, codes


@pytest.mark.parametrize(
    ("name", "pw_key", "stage_key", "options_name"),
    [
        ("qeconverse", "pw_nmr", "qeconverse", "converse_options"),
        ("qeefg", "pw_efg", "qeefg", "efg_options"),
    ],
)
def test_app_builder_preserves_separate_code_resources(inputs, name, pw_key, stage_key, options_name):
    from aiidalab_qe_converse.app.workchain import get_builder as nmr_builder
    from aiidalab_qe_converse.app_efg.workchain import get_builder as efg_builder

    structure, parameters, codes = inputs
    builder = (nmr_builder if name == "qeconverse" else efg_builder)(codes, structure, parameters)
    for key, actual in (
        (pw_key, builder.pw_options),
        (stage_key, getattr(builder, options_name)),
    ):
        expected = codes[key]
        assert actual.get_dict() == {
            "resources": {
                "num_machines": expected["nodes"],
                "num_mpiprocs_per_machine": expected["ntasks_per_node"],
                "num_cores_per_mpiproc": expected["cpus_per_task"],
            },
            "max_wallclock_seconds": expected["max_wallclock_seconds"],
        }
    assert builder.pw_parallelization.get_dict() == codes[pw_key]["parallelization"]
    assert builder.scf_parameters.get_dict()["SYSTEM"]["degauss"] == 1e-8
    if name == "qeconverse":
        assert builder.npool.value == 1
        assert builder.target_atoms.get_list() == [0]
    else:
        assert builder.nuclear_data.get_dict() == parameters["qeefg"]["nuclear_data"]


def test_custom_kind_and_json_restored_selection(inputs):
    from aiidalab_qe_converse.app.configuration.model import NMRConfigurationSettingsModel
    from aiidalab_qe_converse.app_efg.configuration.model import EFGConfigurationSettingsModel

    structure, _, _ = inputs
    nmr = NMRConfigurationSettingsModel()
    nmr.structure_uuid = structure.uuid
    assert nmr.atom_info == [(0, "O", "O1")]
    state = json.loads(json.dumps(nmr.get_model_state()))
    nmr.set_model_state(state)
    assert nmr.atom_selection == {0: True}
    assert nmr.target_atoms == [0]
    nmr.include = True
    nmr.atom_selection = {0: False}
    assert nmr.is_blocked

    efg = EFGConfigurationSettingsModel()
    efg.structure_uuid = structure.uuid
    assert efg.atom_info == [(0, "O", "O1")]


def test_configuration_panels_support_tagged_atoms(inputs, monkeypatch):
    from aiida_qe_converse.workflows import common
    from aiidalab_qe_converse.app.configuration.model import NMRConfigurationSettingsModel
    from aiidalab_qe_converse.app.configuration.view import NMRConfigurationSettingPanel
    from aiidalab_qe_converse.app_efg.configuration.model import EFGConfigurationSettingsModel
    from aiidalab_qe_converse.app_efg.configuration.view import EFGConfigurationSettingPanel
    from aiidalab_qe_converse.app_efg.results.model import EFGResultsModel
    from aiidalab_qe_converse.app_efg.results.view import EFGResultsPanel

    structure, _, _ = inputs
    monkeypatch.setattr(common, "list_gipaw_pseudo_families", lambda: ["gipaw_PBE"])
    monkeypatch.setattr(common, "pseudo_status", lambda structure, family: {"O": "O.upf"})
    nmr = NMRConfigurationSettingsModel()
    nmr.structure_uuid = structure.uuid
    nmr_panel = NMRConfigurationSettingPanel(nmr)
    nmr_panel.render()
    nmr_panel.render()
    assert nmr.target_atoms == [0]
    assert len(nmr_panel._atom_checkboxes) == 1

    efg = EFGConfigurationSettingsModel()
    efg.structure_uuid = structure.uuid
    efg_panel = EFGConfigurationSettingPanel(efg)
    efg_panel.render()
    efg_panel.render()
    assert "O" in efg_panel._iso_dropdowns
    efg_panel._q_inputs["O"].value = 1.25
    assert efg.nuclear_data["O"]["Q"] == 1.25
    results = EFGResultsModel()
    results.structure = structure
    assert EFGResultsPanel(results)._atom_element("O11") == "O"


def test_duplicate_legacy_site_labels_are_rejected(inputs):
    from aiidalab_qe_converse.app_efg.workchain import get_builder

    _, parameters, codes = inputs
    structure = orm.StructureData(cell=[[4, 0, 0], [0, 4, 0], [0, 0, 4]])
    structure.append_atom(position=(0, 0, 0), symbols="O", name="O1")
    for _ in range(9):
        structure.append_atom(position=(0, 0, 0), symbols="H")
    structure.append_atom(position=(0, 0, 0), symbols="O", name="O")
    with pytest.raises(ValueError, match="duplicate Converse site labels"):
        get_builder(codes, structure, parameters)


def test_codes_must_share_a_computer():
    from aiidalab_qe_converse.app_common.resources import require_same_computer

    pw = SimpleNamespace(computer=SimpleNamespace(uuid="pw"))
    property_code = SimpleNamespace(computer=SimpleNamespace(uuid="property"))
    with pytest.raises(ValueError, match="same computer"):
        require_same_computer(pw, property_code)


@pytest.mark.parametrize("name", ["qeconverse", "qeefg"])
@pytest.mark.parametrize("setting", ["spin", "soc", "charge"])
def test_unsupported_scientific_settings_fail_explicitly(inputs, name, setting):
    from aiidalab_qe_converse.app.workchain import get_builder as nmr_builder
    from aiidalab_qe_converse.app_efg.workchain import get_builder as efg_builder

    structure, parameters, codes = inputs
    if setting == "spin":
        parameters["workchain"]["spin_type"] = "collinear"
    elif setting == "soc":
        parameters["advanced"]["pw"]["parameters"]["SYSTEM"]["lspinorb"] = True
    else:
        parameters["advanced"]["pw"]["parameters"]["SYSTEM"]["tot_charge"] = 1
    with pytest.raises(ValueError, match="do not support"):
        (nmr_builder if name == "qeconverse" else efg_builder)(codes, structure, parameters)


@pytest.mark.parametrize("name", ["qeconverse", "qeefg"])
def test_hubbard_structures_are_rejected(inputs, name):
    from aiida_quantumespresso.data.hubbard_structure import HubbardStructureData

    from aiidalab_qe_converse.app.workchain import get_builder as nmr_builder
    from aiidalab_qe_converse.app_efg.workchain import get_builder as efg_builder

    structure, parameters, codes = inputs
    hubbard_structure = HubbardStructureData.from_structure(structure)
    with pytest.raises(ValueError, match="do not support Hubbard"):
        (nmr_builder if name == "qeconverse" else efg_builder)(codes, hubbard_structure, parameters)


def test_nmr_requires_a_selected_atom(inputs):
    from aiidalab_qe_converse.app.workchain import get_builder

    structure, parameters, codes = inputs
    parameters["qeconverse"]["target_atoms"] = []
    with pytest.raises(ValueError, match="Select at least one atom"):
        get_builder(codes, structure, parameters)


def test_qe_app_builder_exposes_both_plugin_resources(inputs):
    from aiidalab_qe.workflows import QeAppWorkChain

    structure, parameters, codes = inputs
    parameters["workchain"]["properties"] = ["qeconverse", "qeefg"]
    parameters["advanced"]["pw"]["parameters"]["CONTROL"] = {}
    parameters["advanced"]["pw"]["pseudos"] = {}
    parameters["advanced"]["optimization_maxsteps"] = 100
    parameters["advanced"]["clean_workdir"] = False
    parameters["codes"] = {
        "qeconverse": {
            "codes": {key: {**codes[key], "code": codes[key]["code"].uuid} for key in ("pw_nmr", "qeconverse")}
        },
        "qeefg": {"codes": {key: {**codes[key], "code": codes[key]["code"].uuid} for key in ("pw_efg", "qeefg")}},
    }

    builder = QeAppWorkChain.get_builder_from_protocol(structure, parameters)
    assert builder.qeconverse.pw_options.get_dict()["resources"]["num_machines"] == 2
    assert builder.qeefg.efg_options.get_dict()["resources"]["num_machines"] == 1


@pytest.mark.parametrize("name", ["qeconverse", "qeefg"])
def test_relaxed_structure_is_used(name, inputs):
    from aiidalab_qe_converse.app.workchain import workchain_and_builder as nmr
    from aiidalab_qe_converse.app_efg.workchain import workchain_and_builder as efg

    structure, _, _ = inputs
    relaxed = structure.clone()
    workflow_inputs = SimpleNamespace(structure=structure)
    (nmr if name == "qeconverse" else efg)["update_inputs"](workflow_inputs, SimpleNamespace(current_structure=relaxed))
    assert workflow_inputs.structure is relaxed


def test_efg_spectrum_renders_powder_and_single_crystal(inputs, monkeypatch):
    from plotly.graph_objects import FigureWidget

    from aiidalab_qe_converse.app_efg.results.model import EFGResultsModel
    from aiidalab_qe_converse.app_efg.results.view import EFGResultsPanel

    structure, _, _ = inputs
    model = EFGResultsModel()
    model.structure = structure
    model.atom_labels = ["O11"]
    model.quadrupolar_parameters = {"O11": {"Q": -2.558, "I": 2.5}}
    model.efg_tensors = {"O11": [[-0.1, 0, 0], [0, -0.2, 0], [0, 0, 0.3]]}
    panel = EFGResultsPanel(model)
    panel._init_qi_by_atom()
    with monkeypatch.context() as patch:
        patch.setattr(EFGResultsPanel, "_recompute_spectrum", lambda self: None)
        panel._render_spectrum_section()
    panel._spec_npts.value = 8
    assert isinstance(panel._spec_plot.children[0], FigureWidget)
    assert panel._spec_export["blocks"]

    panel._spec_overlay.value = True
    assert isinstance(panel._spec_plot.children[0], FigureWidget)
    assert len(panel._spec_export["blocks"]) == 2
    panel._spec_mode.value = "single"
    assert isinstance(panel._spec_plot.children[0], FigureWidget)
    assert panel._spec_export["blocks"]
