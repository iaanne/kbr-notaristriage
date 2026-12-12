"""Collect reproducible Pellet witnesses and a review inventory, never infer in Python.

Run from the project root: python demo/audit_release.py
Generated files are evidence, not a register of professional approvals.
"""
from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'web'))
import pellet_runtime
from ontology_model import TTL, metrics, rules

CATALOG = ROOT / 'demo/kasus-audit-independen.json'
OUTPUT = ROOT / 'bukti-validasi/penutupan-teknis/audit'


def cases():
    return json.loads(CATALOG.read_text())


def check_expected(case, actual):
    expected = case.get('expected')
    if expected is None:
        return None  # An observation requiring review is never a passing test.
    return (actual['status'] == expected['status']
            and set(expected['codes']) <= set(actual['aturan'])
            and set(expected['statuses']) <= set(actual['status_terinferensi']))


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    catalog = rules()
    known_codes = {r['kode'] for r in catalog}
    witnesses = defaultdict(list)
    results = []
    for case in cases():
        actual = pellet_runtime.infer_task(case['task'], case['facts'])
        assert set(actual['aturan']) <= known_codes, actual['aturan']
        for code in actual['aturan']:
            witnesses[code].append(case['id'])
        results.append(case | {'actual': actual, 'technical_expectation_met': check_expected(case, actual)})
    evidence = {
        'ontology_sha256': hashlib.sha256(TTL.read_bytes()).hexdigest(),
        'catalog_sha256': hashlib.sha256(CATALOG.read_bytes()).hexdigest(),
        'metrics': metrics(),
        'engine': 'Protégé 5.2.0 / Pellet 2.2.0',
        'legal_validation': 'pending; no professional approval supplied',
        'results': results,
    }
    (OUTPUT / 'hasil-kasus.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + '\n')
    # Reproduce the old form boundary, then compare the current integration on
    # identical case data. The professional interpretation remains unresolved.
    observed = next(c for c in results if c['id'] == 'W-radd-pasangan-form')
    fields = pellet_runtime.form_facts(observed['task'], observed['facts'])
    screened = pellet_runtime._infer_fields('waris', fields)
    paired = observed['actual']
    diagnostic = {
        'ontology_sha256': evidence['ontology_sha256'],
        'case_id': observed['id'],
        'note': 'Exact fixed-share arithmetic feeds a second Pellet request. '
                'Pellet classifies radd and blocks the draft; spouse entitlement remains pending.',
        'form_fields': fields, 'screening_without_total': screened, 'after_fixed_share_total': paired,
    }
    (OUTPUT / 'reproduksi-radd-rdf.json').write_text(json.dumps(diagnostic, ensure_ascii=False, indent=2) + '\n')
    if (screened['status'] != 'status_siapDiperiksaProfesional' or 'RA05' in screened['aturan']
            or paired['status'] != 'status_perluVerifikasi'
            or paired['total_bagian_tetap'] != '3/4'
            or not {'RA04', 'RA05', 'RA09'} <= set(paired['aturan'])
            or 'RA06' in paired['aturan']):
        raise RuntimeError('Paired radd diagnostic did not reproduce; inspect actual evidence')
    # Regeneration never overwrites handwritten review decisions.
    with (OUTPUT / 'inventaris-review.csv').open('w', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(['kode', 'task_metadata', 'judul', 'sumber_tertulis', 'url_tersimpan',
                         'status_rdf', 'premis', 'kesimpulan', 'tindakan', 'saksi_katalog_ini'])
        for r in catalog:
            writer.writerow([r['kode'], r['domain'], r['judul'], r['sumber'], r['tautan_sumber'],
                             r['status'], r['anteseden'], r['konsekuen'], r['tindakan'],
                             ';'.join(witnesses[r['kode']])])
    witnessed_rules = {r['iri'] for r in catalog if witnesses[r['kode']]}
    without_url = [r['kode'] for r in catalog if not r['tautan_sumber']]
    unobserved = [r['kode'] for r in catalog if not witnesses[r['kode']]]
    failures = [r['id'] for r in results if r['technical_expectation_met'] is False]
    observations = [r['id'] for r in results if r['technical_expectation_met'] is None]
    summary = {
        'ontology_sha256': evidence['ontology_sha256'],
        'cases_with_technical_assertions': len(results) - len(observations),
        'failed_technical_expectations': failures,
        'review_observations': observations,
        'audit_codes_witnessed_in_this_catalog': len(known_codes - set(unobserved)),
        'executable_rules_witnessed_in_this_catalog': len(witnessed_rules),
        'audit_codes_not_witnessed_in_this_catalog': unobserved,
        'audit_codes_without_stored_url': without_url,
        'scope_note': 'No witness here does not prove unreachable. A URL does not prove legal validity.',
        'professional_release': 'HOLD: pending semantic decisions and legal validation',
    }
    (OUTPUT / 'ringkasan.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: v for k, v in summary.items() if not isinstance(v, list)}, ensure_ascii=False))
    if failures:
        raise SystemExit('Technical expectations failed: ' + ', '.join(failures))


if __name__ == '__main__':
    main()
