"""Independent combined-risk cases use the production OWL/Pellet path."""
import sys
from pathlib import Path

import pytest
from test_pellet_runtime import pellet_runtime, READY

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'demo'))
from audit_release import cases, check_expected


@pytest.mark.parametrize('case', [c for c in cases() if 'expected' in c], ids=lambda c: c['id'])
def test_combined_risks_and_complex_supported_inputs(case):
    result = pellet_runtime.infer_task(case['task'], case['facts'])
    assert check_expected(case, result), (case['id'], result)
    from ontology_model import rules
    assessment = pellet_runtime.assess_task(case['task'], case['facts'], {r['kode']: r for r in rules()})
    assert assessment['boleh_buat_draf'] == (case['expected']['status'] == READY)
