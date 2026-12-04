"""Universal ARINC 429 Avionics LRU Auto-Detection Engine.

Classifies any connected Avionics LRU (LRA, DME, VOR, ILS, MMR, ADF, ATC,
VHF, HF, VDR, or CFDS/CMC peer) from live ARINC 429 RX labels across all
channels using a two-tier strategy:
  1. Label 377 Equipment ID (exact ARINC 429 / Collins / Airbus / Boeing ID).
  2. Signature label fingerprinting across active RX channels.
"""
from __future__ import annotations

from typing import Any


# Standard ARINC 429 Label 377 Equipment IDs (3-hex-digit code)
EQUIPMENT_ID_377_MAP: dict[str, dict[str, str]] = {
    "007": {"profile_id": "radio_alt", "name": "707 LRA", "title": "Radio Altimeter (LRA)", "characteristic": "ARINC 707"},
    "008": {"profile_id": "", "name": "708 WXR", "title": "Weather Radar (WXR)", "characteristic": "ARINC 708"},
    "009": {"profile_id": "dme", "name": "709 DME", "title": "Distance Measuring Equipment (DME)", "characteristic": "ARINC 709"},
    "010": {"profile_id": "ils", "name": "710 ILS", "title": "Instrument Landing System (ILS)", "characteristic": "ARINC 710"},
    "011": {"profile_id": "vor", "name": "711 VOR", "title": "VHF Omnidirectional Range (VOR)", "characteristic": "ARINC 711"},
    "012": {"profile_id": "adf_032", "name": "712 ADF", "title": "Automatic Direction Finder (ADF)", "characteristic": "ARINC 712"},
    "016": {"profile_id": "vhf_comm", "name": "716 VHF", "title": "VHF Communication Transceiver", "characteristic": "ARINC 716"},
    "018": {"profile_id": "atc_xpdr", "name": "718 ATC", "title": "ATC Mode S Transponder", "characteristic": "ARINC 718"},
    "019": {"profile_id": "hf_719", "name": "719 HF", "title": "HF Communication Transceiver", "characteristic": "ARINC 719"},
    "023": {"profile_id": "", "name": "723 GPWS", "title": "Ground Proximity Warning System", "characteristic": "ARINC 723"},
    "024": {"profile_id": "hf_acars", "name": "724 ACARS", "title": "ACARS Management Unit", "characteristic": "ARINC 724"},
    "027": {"profile_id": "", "name": "727 MLS", "title": "Microwave Landing System (MLS)", "characteristic": "ARINC 727"},
    "035": {"profile_id": "", "name": "735 TCAS", "title": "Traffic Alert & Collision Avoidance", "characteristic": "ARINC 735"},
    "050": {"profile_id": "vdr_750", "name": "750 VDR", "title": "VHF Data Radio (VDR)", "characteristic": "ARINC 750"},
    "053": {"profile_id": "hfdu_753", "name": "753 HFDU", "title": "HF Data Radio / HFDU", "characteristic": "ARINC 753"},
    "055": {"profile_id": "mmr_755", "name": "755 MMR", "title": "Multi-Mode Receiver (MMR)", "characteristic": "ARINC 755"},
}


# Signature label definitions for every Avionics LRU in the T1200B Standard catalog
LRU_SIGNATURES: list[dict[str, Any]] = [
    {
        "profile_id": "radio_alt",
        "catalog_id": "radio_alt",
        "name": "707 LRA",
        "title": "Radio Altimeter (LRA)",
        "characteristic": "ARINC 707",
        "eq_ids": {"007"},
        "primary_labels": {"164", "165"},
        "secondary_labels": {"354", "350", "377", "270"},
    },
    {
        "profile_id": "dme",
        "catalog_id": "dme",
        "name": "709 DME",
        "title": "Distance Measuring Equipment (DME)",
        "characteristic": "ARINC 709",
        "eq_ids": {"009"},
        "primary_labels": {"202", "201", "035"},
        "secondary_labels": {"246", "247", "350", "377"},
    },
    {
        "profile_id": "vor",
        "catalog_id": "vor",
        "name": "711 VOR",
        "title": "VHF Omnidirectional Range (VOR)",
        "characteristic": "ARINC 711",
        "eq_ids": {"011"},
        "primary_labels": {"222", "034"},
        "secondary_labels": {"024", "027", "100", "110", "242", "243", "350", "377"},
    },
    {
        "profile_id": "ils",
        "catalog_id": "ils",
        "name": "710 ILS",
        "title": "Instrument Landing System (ILS)",
        "characteristic": "ARINC 710",
        "eq_ids": {"010"},
        "primary_labels": {"173", "174", "033"},
        "secondary_labels": {"017", "105", "357", "350", "377"},
    },
    {
        "profile_id": "mmr_755",
        "catalog_id": "mmr_755",
        "name": "755 MMR",
        "title": "Multi-Mode Receiver (MMR)",
        "characteristic": "ARINC 755",
        "eq_ids": {"055"},
        "primary_labels": {"076", "101", "102", "103", "110", "111"},
        "secondary_labels": {"173", "174", "033", "017", "125", "247", "350", "377"},
    },
    {
        "profile_id": "adf_032",
        "catalog_id": "adf_032",
        "name": "712 ADF",
        "title": "Automatic Direction Finder (ADF)",
        "characteristic": "ARINC 712",
        "eq_ids": {"012"},
        "primary_labels": {"162", "032"},
        "secondary_labels": {"350", "377"},
    },
    {
        "profile_id": "atc_xpdr",
        "catalog_id": "atc_xpdr",
        "name": "718 ATC",
        "title": "ATC Mode S Transponder",
        "characteristic": "ARINC 718",
        "eq_ids": {"018"},
        "primary_labels": {"031", "203", "013"},
        "secondary_labels": {"270", "350", "377"},
    },
    {
        "profile_id": "vhf_comm",
        "catalog_id": "vhf_comm",
        "name": "716 VHF",
        "title": "VHF Communication (25 kHz)",
        "characteristic": "ARINC 716",
        "eq_ids": {"016"},
        "primary_labels": {"030"},
        "secondary_labels": {"350", "377"},
    },
    {
        "profile_id": "vhf_833",
        "catalog_id": "vhf_833",
        "name": "716 VHF 8.33",
        "title": "VHF Communication (8.33 kHz)",
        "characteristic": "ARINC 716",
        "eq_ids": set(),
        "primary_labels": {"047"},
        "secondary_labels": {"350", "377"},
    },
    {
        "profile_id": "hf_719",
        "catalog_id": "hf_719",
        "name": "719 HF",
        "title": "HF Communication Transceiver",
        "characteristic": "ARINC 719",
        "eq_ids": {"019"},
        "primary_labels": {"037"},
        "secondary_labels": {"205", "206", "207", "350", "377"},
    },
    {
        "profile_id": "hfdu_753",
        "catalog_id": "hfdu_753",
        "name": "753 HFDU",
        "title": "HF Data Radio (HFDU / HFDR)",
        "characteristic": "ARINC 753",
        "eq_ids": {"053"},
        "primary_labels": {"205", "206", "207"},
        "secondary_labels": {"037", "350", "377"},
    },
    {
        "profile_id": "vdr_750",
        "catalog_id": "vdr_750",
        "name": "750 VDR",
        "title": "VHF Data Radio (VDR)",
        "characteristic": "ARINC 750",
        "eq_ids": {"050"},
        "primary_labels": {"172"},
        "secondary_labels": {"270", "350", "377"},
    },
    {
        "profile_id": "",
        "catalog_id": "",
        "name": "CFDS / CMC",
        "title": "Maintenance Bus / Peer Tester (CFDS / CMC)",
        "characteristic": "ABD0018 / ARINC 604",
        "eq_ids": set(),
        "primary_labels": {"227", "356", "355"},
        "secondary_labels": {"350", "125", "126", "155", "156", "170", "260"},
    },
]


def decode_label377_equipment_id(raw_word: int) -> str | None:
    """Extract 3-hex-digit ARINC 429 Label 377 Equipment ID from a 32-bit word."""
    w = int(raw_word) & 0xFFFFFFFF
    # Reject stuck/floating/shorted bus garbage (all-0s or all-1s)
    if w in (0x00000000, 0xFFFFFFFF):
        return None
    # Standard ARINC 429 bits 11..22 (data19 low 12 bits)
    eq_std = f"{(w >> 10) & 0xFFF:03X}"
    if eq_std in EQUIPMENT_ID_377_MAP:
        return eq_std
    # Alternate 2-bit padded layout (bits 13..24)
    eq_alt = f"{(w >> 12) & 0xFFF:03X}"
    if eq_alt in EQUIPMENT_ID_377_MAP:
        return eq_alt
    if ((w >> 10) & 0xFFF) != 0 and eq_std != "FFF":
        return eq_std
    return None


def detect_connected_lrus(
    observed_labels: list[dict[str, Any]],
) -> dict[str, Any]:
    """Identify the connected Avionics LRU from live received ARINC 429 words.

    Args:
        observed_labels: list of dicts containing at least:
            {"label": "164", "raw": int, "bus": "A", "hits": int, ...}

    Returns:
        Structured classification result with top detected LRU, confidence,
        detection method, Equipment ID (if Label 377 seen), and ranked candidates.
    """
    if not observed_labels:
        return {
            "status_code": "DISCONNECTED",
            "status_level": "danger",
            "status": "NO LRU SIGNAL DETECTED",
            "detail": "Listening passively on ARINC 429 RX channels. Connect an LRU or run a DME wake-up probe.",
            "detected": None,
            "eq_id_377": None,
            "candidates": [],
        }

    label_set: set[str] = set()
    buses_by_label: dict[str, set[str]] = {}
    eq_id_377: str | None = None

    for item in observed_labels:
        raw_val = item.get("raw")
        if raw_val is not None and (int(raw_val) & 0xFFFFFFFF) in (0x00000000, 0xFFFFFFFF):
            continue
        lbl = str(item.get("label") or "").strip().zfill(3)
        if not lbl or lbl == "000":
            continue
        label_set.add(lbl)
        bus = str(item.get("bus") or "A").upper()
        buses_by_label.setdefault(lbl, set()).add(bus)
        if lbl == "377" and raw_val is not None:
            decoded_eq = decode_label377_equipment_id(int(raw_val))
            if decoded_eq and (eq_id_377 is None or decoded_eq in EQUIPMENT_ID_377_MAP):
                eq_id_377 = decoded_eq

    candidates: list[dict[str, Any]] = []
    for sig in LRU_SIGNATURES:
        eq_match = bool(eq_id_377 and eq_id_377 in sig["eq_ids"])
        prim_hits = sorted(label_set & sig["primary_labels"])
        sec_hits = sorted(label_set & sig["secondary_labels"])

        if not eq_match and not prim_hits:
            continue

        score = (100 if eq_match else 0) + len(prim_hits) * 45 + len(sec_hits) * 10
        # Compute clean 0-100 confidence
        if eq_match and prim_hits:
            confidence = 100
        elif eq_match:
            confidence = 95
        elif len(prim_hits) >= 2:
            confidence = min(98, 85 + len(sec_hits) * 4)
        else:
            confidence = min(90, 72 + len(sec_hits) * 6)

        matched = sorted(set(prim_hits) | set(sec_hits) | ({"377"} if eq_match else set()))
        active_buses = sorted({b for lbl in matched for b in buses_by_label.get(lbl, set())})

        reasons: list[str] = []
        if eq_match:
            reasons.append(f"Label 377 Equipment ID 0x{eq_id_377}")
        if prim_hits:
            reasons.append(f"Signature Labels {', '.join(prim_hits)}")
        if sec_hits:
            reasons.append(f"Aux Labels {', '.join(sec_hits)}")

        candidates.append({
            "profile_id": sig["profile_id"],
            "catalog_id": sig["catalog_id"],
            "name": sig["name"],
            "title": sig["title"],
            "characteristic": sig["characteristic"],
            "score": score,
            "confidence": confidence,
            "eq_id_match": eq_match,
            "matched_labels": matched,
            "primary_labels": prim_hits,
            "active_buses": active_buses,
            "method": " + ".join(reasons),
        })

    # Fallback: unknown Equipment ID 377 that wasn't in LRU_SIGNATURES (e.g. WXR 008, GPWS 023, TCAS 035)
    if eq_id_377 and eq_id_377 in EQUIPMENT_ID_377_MAP and not any(c["eq_id_match"] for c in candidates):
        info = EQUIPMENT_ID_377_MAP[eq_id_377]
        candidates.append({
            "profile_id": info["profile_id"],
            "catalog_id": info["profile_id"],
            "name": info["name"],
            "title": info["title"],
            "characteristic": info["characteristic"],
            "score": 100,
            "confidence": 95,
            "eq_id_match": True,
            "matched_labels": ["377"],
            "primary_labels": [],
            "active_buses": sorted(buses_by_label.get("377", {"A"})),
            "method": f"Label 377 Equipment ID 0x{eq_id_377}",
        })

    candidates.sort(key=lambda c: (c["score"], c["confidence"], len(c["matched_labels"])), reverse=True)

    if candidates:
        top = candidates[0]
        bus_str = ", ".join(f"RX-{b}" for b in top["active_buses"]) or "RX-A"
        return {
            "status_code": "DETECTED",
            "status_level": "ok",
            "status": f"DETECTED: {top['name']} — {top['title']}",
            "detail": f"Active on {bus_str} ({top['characteristic']}) · {top['method']} · Confidence {top['confidence']}%",
            "detected": top,
            "eq_id_377": eq_id_377,
            "candidates": candidates[:5],
        }

    # Traffic exists on bus, but labels don't match a known Avionics LRU signature
    all_buses = sorted({str(item.get("bus") or "A").upper() for item in observed_labels})
    sample_labels = ", ".join(sorted(label_set)[:6])
    return {
        "status_code": "UNKNOWN_TRAFFIC",
        "status_level": "warn",
        "status": "ARINC 429 TRAFFIC DETECTED (UNCLASSIFIED LRU)",
        "detail": f"Received labels [{sample_labels}] on {', '.join('RX-' + b for b in all_buses)} without a known LRU signature.",
        "detected": None,
        "eq_id_377": eq_id_377,
        "candidates": [],
    }
