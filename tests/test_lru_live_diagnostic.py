"""Tests for Universal Avionics LRU Auto-Detect Live Diagnostic."""
from __future__ import annotations

from pathlib import Path
from fastapi.testclient import TestClient

from ate_platform.device.lru_detect import decode_label377_equipment_id, detect_connected_lrus
from ate_platform.web.app import create_app
from ate_platform.web.arinc_session import ArincSession


REPO_ROOT = Path(__file__).resolve().parents[1]


def test_detect_connected_lrus_all_major_avionic_types():
    # 1. Collins LRA-900 (Radio Altimeter) with Label 164, 165, 354, 377 (EQ 007)
    raw_377_lra = 0x80001CFF  # bits 11..22 = 0x007
    assert decode_label377_equipment_id(raw_377_lra) == "007"
    res_lra = detect_connected_lrus([
        {"label": "164", "raw": 0x60001074, "bus": "A"},
        {"label": "165", "raw": 0x00001075, "bus": "A"},
        {"label": "354", "raw": 0x2D2D2DEC, "bus": "A"},
        {"label": "377", "raw": raw_377_lra, "bus": "A"},
    ])
    assert res_lra["status_code"] == "DETECTED"
    assert res_lra["detected"]["profile_id"] == "radio_alt"
    assert res_lra["detected"]["name"] == "707 LRA"
    assert res_lra["detected"]["confidence"] == 100
    assert res_lra["eq_id_377"] == "007"

    # 2. DME-900 without Label 377 (pure signature labels 035, 202, 201)
    res_dme = detect_connected_lrus([
        {"label": "035", "raw": 0x0000001D, "bus": "A"},
        {"label": "202", "raw": 0x61900082, "bus": "A"},
        {"label": "201", "raw": 0x00000081, "bus": "A"},
    ])
    assert res_dme["status_code"] == "DETECTED"
    assert res_dme["detected"]["profile_id"] == "dme"
    assert res_dme["detected"]["name"] == "709 DME"

    # 3. VOR (222 + 034)
    res_vor = detect_connected_lrus([
        {"label": "222", "raw": 0x60000092, "bus": "A"},
        {"label": "034", "raw": 0x0000001C, "bus": "A"},
    ])
    assert res_vor["detected"]["profile_id"] == "vor"

    # 4. ILS (173 + 174 + 033)
    res_ils = detect_connected_lrus([
        {"label": "173", "raw": 0x6000007B, "bus": "B"},
        {"label": "174", "raw": 0x6000007C, "bus": "B"},
        {"label": "033", "raw": 0x0000001B, "bus": "B"},
    ])
    assert res_ils["detected"]["profile_id"] == "ils"
    assert "B" in res_ils["detected"]["active_buses"]

    # 5. ADF (162 + 032)
    res_adf = detect_connected_lrus([
        {"label": "162", "raw": 0x60000072, "bus": "A"},
        {"label": "032", "raw": 0x0000001A, "bus": "A"},
    ])
    assert res_adf["detected"]["profile_id"] == "adf_032"

    # 6. ATC Transponder (031 + 203)
    res_atc = detect_connected_lrus([
        {"label": "031", "raw": 0x00000019, "bus": "A"},
        {"label": "203", "raw": 0x60000083, "bus": "A"},
    ])
    assert res_atc["detected"]["profile_id"] == "atc_xpdr"

    # 7. VHF 8.33 (047)
    res_vhf833 = detect_connected_lrus([{"label": "047", "raw": 0x00000027, "bus": "A"}])
    assert res_vhf833["detected"]["profile_id"] == "vhf_833"

    # 8. CFDS / CMC peer tester (227 + 356)
    res_cfds = detect_connected_lrus([
        {"label": "227", "raw": 0x80007097, "bus": "A"},
        {"label": "356", "raw": 0x41634AEE, "bus": "A"},
    ])
    assert res_cfds["detected"]["name"] == "CFDS / CMC"

    # 9. Empty -> DISCONNECTED
    res_empty = detect_connected_lrus([])
    assert res_empty["status_code"] == "DISCONNECTED"
    assert res_empty["detected"] is None


def test_session_and_api_lru_live_diagnostic():
    app = create_app(simulation=True)
    with TestClient(app) as client:
        r_login = client.post("/api/auth/login", json={"pin": "2468"})
        assert r_login.status_code == 200

        # Empty initially -> DISCONNECTED
        r0 = client.get("/api/arinc/lru/diagnostic?bus=ALL&sim_scenario=disconnected")
        assert r0.status_code == 200
        d0 = r0.json()
        assert d0["status_code"] == "DISCONNECTED"

        # Simulate LRA -> auto-detects 707 LRA (radio_alt)
        r_lra = client.post("/api/arinc/lru/diagnostic", json={"bus": "ALL", "probe": "none", "sim_scenario": "lra"})
        assert r_lra.status_code == 200
        d_lra = r_lra.json()
        assert d_lra["status_code"] == "DETECTED"
        assert d_lra["detected"]["profile_id"] == "radio_alt"
        assert d_lra["eq_id_377"] == "007"
        assert any(w["label"] == "164" for w in d_lra["observed_words"])

        # Simulate DME -> auto-detects 709 DME (dme)
        r_dme = client.post("/api/arinc/lru/diagnostic", json={"bus": "ALL", "probe": "dme", "sim_scenario": "dme"})
        assert r_dme.status_code == 200
        d_dme = r_dme.json()
        assert d_dme["status_code"] == "DETECTED"
        assert d_dme["detected"]["profile_id"] == "dme"
        assert d_dme["eq_id_377"] == "009"

        # Simulate VOR -> auto-detects 711 VOR
        r_vor = client.get("/api/arinc/lru/diagnostic?bus=ALL&sim_scenario=vor")
        assert r_vor.status_code == 200
        assert r_vor.json()["detected"]["profile_id"] == "vor"

        # Simulate ILS -> auto-detects 710 ILS
        r_ils = client.get("/api/arinc/lru/diagnostic?bus=ALL&sim_scenario=ils")
        assert r_ils.status_code == 200
        assert r_ils.json()["detected"]["profile_id"] == "ils"

    # Verify session opens RX filters cleanly even after DME filter was set
    sess = ArincSession(simulation=True)
    sess.rx["A"].filter_labels = ["035", "201", "202"]
    diag = sess.lru_live_diagnostic(bus="ALL", probe="none", sim_scenario="lra")
    assert sess.rx["A"].filter_labels == []
    assert diag["detected"]["profile_id"] == "radio_alt"


def test_ui_moved_live_diagnostic_from_dme_to_avionics_lru_main_page():
    js_text = (REPO_ROOT / "web" / "arinc.js").read_text(encoding="utf-8")
    # Present on Avionics LRU main page (renderLruPicker)
    assert 'id="btn-lru-live-diag"' in js_text
    assert 'pushScreen("lru_diagnostic")' in js_text
    assert "function renderLruDiagnostic(" in js_text
    assert "/api/arinc/lru/diagnostic" in js_text

    # Removed from all DME screens
    for forbidden_id in (
        "btn-dme-live-diag",
        "btn-dme-card-diag",
        "btn-dme-single-diag",
        "btn-dme-multi-diag",
        "btn-dme-std-diag",
    ):
        assert forbidden_id not in js_text, f"Found leftover DME diagnostic button: {forbidden_id}"
