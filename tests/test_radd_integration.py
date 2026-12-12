from decimal import Decimal
from fractions import Fraction

import pytest

from test_pellet_runtime import pellet_runtime, READY, REFER, REVIEW, RULES, WARIS


@pytest.mark.parametrize(("heirs", "total"), [
    ({"suami": 1, "anak_perempuan": 1}, "3/4"),
    ({"istri": 1, "anak_perempuan": 1, "ibu": 1}, "19/24"),
    ({"istri": 1}, "1/4"),
])
def test_pellet_blocks_spouse_radd_before_final_fractions_or_draft(heirs, total):
    facts = WARIS | {"ahli_waris": heirs}
    result = pellet_runtime.infer_task("waris", facts)
    assert result["total_bagian_tetap"] == total
    assert result["status_perhitungan"] == ["status_radd"]
    assert result["status"] == REVIEW and READY in result["status_terinferensi"]
    assert {"RA04", "RA05", "RA09"} <= set(result["aturan"])
    assert "RA06" not in result["aturan"] and "ringkasan_radd" not in result["keluaran"]
    assessment = pellet_runtime.assess_task("waris", facts, RULES)
    assert not assessment["boleh_buat_draf"] and assessment["simulasi_waris"] is None
    assert any("siapa yang berhak atas sisa" in line for line in assessment["laporan_kesiapan"])


@pytest.mark.parametrize(("heirs", "calculation", "codes", "shares"), [
    ({"anak_perempuan": 1, "ibu": 1}, "status_radd", {"RA04", "RA06", "RA09"},
     {"anak_perempuan_1": "3/4", "ibu": "1/4"}),
    ({"istri": 1, "anak_laki_laki": 1, "anak_perempuan": 1}, "status_sisaAshabah", {"RA03", "RA07"},
     {"istri_1": "1/8", "anak_laki_laki_1": "7/12", "anak_perempuan_1": "7/24"}),
    ({"istri": 1, "ayah": 1, "anak_perempuan": 1}, "status_sisaAshabah", {"RA03", "RA08"},
     {"istri_1": "1/8", "ayah": "3/8", "anak_perempuan_1": "1/2"}),
    ({"suami": 1, "ayah": 1, "ibu": 1, "anak_perempuan": 2}, "status_aul", {"RA02"},
     {"suami": "1/5", "ayah": "2/15", "ibu": "2/15", "anak_perempuan_1": "4/15",
      "anak_perempuan_2": "4/15"}),
    ({"suami": 1, "ayah": 1, "ibu": 1, "anak_perempuan": 1}, "status_aul", {"RA02"},
     {"suami": "3/13", "ayah": "2/13", "ibu": "2/13", "anak_perempuan_1": "6/13"}),
    ({"anak_laki_laki": 1}, "status_sisaAshabah", {"RA03", "RA07"}, {"anak_laki_laki_1": "1"}),
])
def test_pellet_classification_and_exact_conservation(heirs, calculation, codes, shares):
    assessment = pellet_runtime.assess_task("waris", WARIS | {"ahli_waris": heirs}, RULES)
    assert assessment["status_perhitungan"] == [calculation]
    assert assessment["boleh_buat_draf"]
    active = {row["aturan"] for row in assessment["jejak"]}
    assert codes <= active and "RA05" not in active
    parts = assessment["simulasi_waris"]["bagian"]
    actual = {p["ahli"]: Fraction(p["bagian"]) for p in parts}
    assert actual == {heir: Fraction(share) for heir, share in shares.items()}
    estate = Fraction(assessment["simulasi_waris"]["tirkah"]["tirkah_bersih"])
    assert sum(fraction * estate for fraction in actual.values()) == estate == 12_000_000


def test_editing_radd_case_rechecks_will_debts_and_removes_stale_blocker():
    facts = WARIS | {"ahli_waris": {"suami": 1, "anak_perempuan": 1},
                     "harta_kotor": 1_500, "biaya_jenazah": 50, "hutang": 100,
                     "wasiat": 750, "wasiat_jelas": "Ya", "wasiat_untuk_ahli_waris": "Tidak",
                     "semua_ahli_waris_setuju_wasiat": "Tidak"}
    first = pellet_runtime.assess_task("waris", facts, RULES)
    assert first["simulasi_waris"] is None and not first["boleh_buat_draf"]
    assert {Decimal(v) for v in first["nilai_terinferensi"]["tirkahBersih"]} == {Decimal(900)}
    corrected = pellet_runtime.assess_task("waris", facts | {
        "ahli_waris": {"suami": 1, "anak_laki_laki": 1, "anak_perempuan": 1},
    }, RULES)
    assert corrected["boleh_buat_draf"]
    assert corrected["status_perhitungan"] == ["status_sisaAshabah"]
    assert "RA05" not in {row["aturan"] for row in corrected["jejak"]}
    result = corrected["simulasi_waris"]
    estate = Fraction(result["tirkah"]["tirkah_bersih"])
    assert estate == 900
    assert sum(Fraction(p["bagian"]) * estate for p in result["bagian"]) == estate


@pytest.mark.parametrize(("overrides", "status"), [
    ({"calon_lain": "Belum diketahui"}, REVIEW),
    ({"ahli_waris": {"suami": 1, "istri": 1, "anak_perempuan": 1}}, REVIEW),
    ({"rezim": "KUHPerdata"}, REVIEW),
    ({"ahli_waris": {"suami": 1, "ahli_waris_pengganti": 1}}, REFER),
])
def test_no_radd_assumptions_when_regime_or_family_evidence_is_unresolved(overrides, status):
    facts = WARIS | {"ahli_waris": {"suami": 1, "anak_perempuan": 1}} | overrides
    result = pellet_runtime.infer_task("waris", facts)
    assert result["status"] == status
    assert not result["status_perhitungan"] and "total_bagian_tetap" not in result
    assert not {"RA04", "RA05", "RA06"} & set(result["aturan"])


def test_unknown_ashabah_and_invalid_fraction_do_not_entail_radd():
    fields = pellet_runtime.form_facts("waris", WARIS | {
        "ahli_waris": {"suami": 1, "anak_perempuan": 1},
    })
    fields["nilaiAdaAyah"] = "nilai_belumDiketahui"
    positive_fraction = fields | {"int:jumlahPembilang": "3", "int:jumlahPenyebut": "4"}
    unknown = pellet_runtime._infer_fields("waris", positive_fraction)
    assert not unknown["status_perhitungan"]
    invalid = pellet_runtime._infer_fields("waris", fields | {
        "nilaiAdaAshabah": "nilai_tidak", "int:jumlahPembilang": "0", "int:jumlahPenyebut": "0",
    })
    assert not invalid["status_perhitungan"]


def test_conflicting_ashabah_cannot_override_review():
    fields = pellet_runtime.form_facts("waris", WARIS | {
        "ahli_waris": {"suami": 1, "anak_perempuan": 1},
    })
    conflict = pellet_runtime._infer_fields("waris", fields | {
        "int:jumlahPembilang": "3", "int:jumlahPenyebut": "4", "nilaiAdaAshabah": "nilai_ya",
    })
    assert conflict["status"] == REVIEW and "RA10" in conflict["aturan"]
    assert "PerkaraDenganFaktaBertentangan" in conflict["kelas"]
