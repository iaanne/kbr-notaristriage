"""Regressions for actual semantic defects, not ontology size targets."""
from decimal import Decimal

import pytest
from test_pellet_runtime import (pellet_runtime, AJB, BALIK, KUASA, WARIS,
                                 READY, REVIEW, REFER, RULES)


def number(result, property_name):
    values = {Decimal(v) for v in result['nilai_terinferensi'].get(property_name, [])}
    assert len(values) == 1, (property_name, result)
    return values.pop()


def test_will_limit_drives_net_estate_instead_of_raw_will():
    facts = WARIS | {'harta_kotor': 600000000, 'biaya_jenazah': 5000000,
                     'hutang': 10000000, 'wasiat': 300000000,
                     'wasiat_jelas': 'Ya', 'wasiat_untuk_ahli_waris': 'Tidak',
                     'semua_ahli_waris_setuju_wasiat': 'Tidak'}
    result = pellet_runtime.infer_task('waris', facts)
    assert {'RT01', 'RT02', 'RT03'} <= set(result['aturan'])
    assert number(result, 'tirkah') == 585000000
    assert number(result, 'batasWasiat') == 195000000
    assert number(result, 'nilaiWasiatBerlaku') == 195000000
    assert number(result, 'tirkahBersih') == 390000000
    # With actual consent the full reported amount may be deducted, subject to
    # the same explicit formal-evidence input. No stale capped result may remain.
    corrected = pellet_runtime.infer_task('waris', facts | {'semua_ahli_waris_setuju_wasiat': 'Ya'})
    assert 'RT03' not in corrected['aturan'] and 'RT18' in corrected['aturan']
    assert number(corrected, 'tirkahBersih') == 285000000


@pytest.mark.parametrize(('amount', 'recipient', 'consent', 'clear', 'effective', 'code'), [
    (0, 'Belum diketahui', 'Belum diketahui', 'Belum diketahui', 0, 'RT17'),
    (1000000, 'Tidak', 'Tidak', 'Ya', 1000000, 'RT19'),
    (4000000, 'Tidak', 'Tidak', 'Ya', 4000000, 'RT19'),
    (1000000, 'Ya', 'Tidak', 'Ya', None, 'RT04'),
    (1000000, 'Tidak', 'Belum diketahui', 'Ya', None, 'RT21'),
    (1000000, 'Belum diketahui', 'Tidak', 'Ya', None, 'RT22'),
    (1000000, 'Tidak', 'Ya', 'Belum diketahui', None, 'RS14'),
    (13000000, 'Tidak', 'Ya', 'Ya', 13000000, 'RT20'),
])
def test_will_boundaries_and_missing_evidence(amount, recipient, consent, clear, effective, code):
    facts = WARIS | {'wasiat': amount, 'wasiat_untuk_ahli_waris': recipient,
                     'semua_ahli_waris_setuju_wasiat': consent, 'wasiat_jelas': clear}
    result = pellet_runtime.infer_task('waris', facts)
    if code:
        assert code in result['aturan']
    if effective is None:
        assert READY not in result['status_terinferensi']
        assert 'nilaiWasiatBerlaku' not in result['nilai_terinferensi']
        assert 'tirkahBersih' not in result['nilai_terinferensi']
    else:
        assert number(result, 'nilaiWasiatBerlaku') == effective
    if amount > 12000000:
        assert result['status'] == REVIEW
        assert 'tirkahBersih' not in result['nilai_terinferensi']


def test_expenses_exceeding_assets_do_not_produce_distributable_estate():
    result = pellet_runtime.infer_task('waris', WARIS | {'hutang': 13000000})
    assert result['status'] == REVIEW and 'RT13' in result['aturan']
    assert 'tirkahBersih' not in result['nilai_terinferensi']


@pytest.mark.parametrize('zero', ['0', '0.0', '0.00'])
def test_decimal_lexical_variants_have_identical_zero_will_inference(zero):
    result = pellet_runtime.infer_task('waris', WARIS | {'wasiat': zero})
    assert 'RT17' in result['aturan']
    assert number(result, 'nilaiWasiatBerlaku') == 0
    assert number(result, 'tirkahBersih') == 12000000


def test_open_world_missing_money_cannot_entail_readiness():
    facts = {k: v for k, v in WARIS.items() if k not in {'harta_kotor', 'biaya_jenazah', 'hutang', 'wasiat'}}
    result = pellet_runtime.infer_task('waris', facts)
    assert READY not in result['status_terinferensi']
    assert 'tirkahBersih' not in result['nilai_terinferensi']


@pytest.mark.parametrize(('task', 'base', 'field', 'adverse'), [
    ('waris', WARIS, 'ada_sengketa', 'Ya'),
    ('balik_nama', BALIK, 'bukti_hak_cocok', 'Tidak'),
    ('ajb', AJB, 'blokir', 'Ya'),
    ('kuasa', KUASA, 'kuasa_aktif', 'Tidak'),
])
def test_corrections_and_full_graph_parity(task, base, field, adverse):
    for facts in (base, base | {field: adverse}, base | {field: 'Belum diketahui'}, base):
        actual = pellet_runtime.infer_task(task, facts)
        full = pellet_runtime.infer_task(task, facts, reference=True)
        assert actual == full
        assessment = pellet_runtime.assess_task(task, facts, RULES)
        assert assessment['boleh_buat_draf'] == (actual['status'] == READY)
    assert pellet_runtime.infer_task(task, base | {field: adverse})['status'] == REFER
    assert pellet_runtime.infer_task(task, base)['status'] == READY


@pytest.mark.parametrize(('role', 'code'), [('AhliWarisAnakLakiLaki', 'RH02'),
                                           ('AhliWarisAnakPerempuan', 'RH03')])
def test_grandchild_branch_requires_review_instead_of_automatic_exclusion(role, code):
    facts = pellet_runtime.form_facts('waris', WARIS)
    facts['heir:child'] = role
    facts['heir:grandchild'] = 'AhliWarisCucu'
    result = pellet_runtime._infer_fields('waris', facts)
    assert code in result['aturan'] and result['status'] == REVIEW
    # The negative case must not trigger a grandchild rule without a grandchild.
    del facts['heir:grandchild']
    assert code not in pellet_runtime._infer_fields('waris', facts)['aturan']


def test_father_without_children_is_held_for_interpretation_review():
    result = pellet_runtime.infer_task('waris', WARIS | {'ahli_waris': {'ayah': 1}})
    assert result['status'] == REVIEW and 'RW04' in result['aturan']


@pytest.mark.parametrize('regime', ['KUHPerdata', 'Adat', 'Belum diketahui'])
def test_khi_substantive_rules_do_not_leak_into_other_or_unknown_regimes(regime):
    fields = pellet_runtime.form_facts('waris', WARIS | {'rezim': regime, 'wasiat': 1000000,
        'wasiat_jelas': 'Ya', 'wasiat_untuk_ahli_waris': 'Ya',
        'semua_ahli_waris_setuju_wasiat': 'Tidak'})
    fields['heir:grandchild'] = 'AhliWarisCucu'
    fields['int:jumlahPembilang'] = '2'
    fields['int:jumlahPenyebut'] = '3'
    fields['nilaiAdaAshabah'] = 'nilai_tidak'
    result = pellet_runtime._infer_fields('waris', fields)
    assert not any(c.startswith(('RH', 'RA')) or c in {'RT04', 'RT16'} for c in result['aturan'])
    assert 'tirkahBersih' not in result['nilai_terinferensi']
