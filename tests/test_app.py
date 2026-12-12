"""API tests for the dashboard server (python tests/test_app.py from the project root).
Verifies the dashboard endpoints run the real backend and respond to edited inputs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import copy
import app as server

client = server.app.test_client()


def _base():
    return client.get("/api/baseline").get_json()


def test_baseline_matches_approved_results():
    d = _base()
    assert d["recommendation"]["recommended_alternative_id"] == "A1"
    assert [r["id"] for r in d["ranking_sorted"]] == ["A1", "A2", "A5", "A3", "A4"]
    assert abs(d["ahp"]["weights"][0] - 0.259855) < 1e-5 and d["ahp"]["acceptable"]
    assert abs(d["ranking"][0]["CC"] - 0.909288) < 1e-5


def test_matrix_edit_changes_ranking_and_winner():
    d = _base(); X = copy.deepcopy(d["inputs"]["decision_matrix"])
    X[1][1] = 0.30                                    # A2 traffic reduction 8% -> 30%
    r = client.post("/api/calculate", json={"decision_matrix": X, "pairwise": d["inputs"]["pairwise"]})
    e = r.get_json(); assert r.status_code == 200
    assert e["recommendation"]["recommended_alternative_id"] == "A2"
    assert e["ranking"][1]["CC"] != d["ranking"][1]["CC"]


def test_pairwise_edit_changes_weights_and_cr():
    d = _base(); A = copy.deepcopy(d["inputs"]["pairwise"])
    A[0][1], A[1][0] = 0.2, 5.0                       # C1 vs C2 : 1 -> 1/5
    e = client.post("/api/calculate", json={"decision_matrix": d["inputs"]["decision_matrix"], "pairwise": A}).get_json()
    assert e["ahp"]["weights"][1] > d["ahp"]["weights"][1] and e["ahp"]["CR"] != d["ahp"]["CR"]


def test_inconsistent_judgments_flagged():
    d = _base(); A = copy.deepcopy(d["inputs"]["pairwise"])
    A[0][1], A[1][0], A[1][2], A[2][1], A[0][2], A[2][0] = 9, 1/9, 9, 1/9, 1/9, 9
    e = client.post("/api/calculate", json={"decision_matrix": d["inputs"]["decision_matrix"], "pairwise": A}).get_json()
    assert e["ahp"]["acceptable"] is False and e["ahp"]["CR"] >= 0.10


def test_bad_inputs_rejected_with_message():
    d = _base(); X = copy.deepcopy(d["inputs"]["decision_matrix"]); X[0][0] = -5
    r = client.post("/api/calculate", json={"decision_matrix": X, "pairwise": d["inputs"]["pairwise"]})
    assert r.status_code == 400 and "error" in r.get_json()
    A = copy.deepcopy(d["inputs"]["pairwise"]); A[0][1] = 3          # breaks reciprocity
    r = client.post("/api/calculate", json={"decision_matrix": d["inputs"]["decision_matrix"], "pairwise": A})
    assert r.status_code == 400
    assert client.post("/api/calculate", json={"decision_matrix": [[None] * 5] * 5, "pairwise": A}).status_code == 400


if __name__ == "__main__":
    n = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); n += 1; print("[PASS]", name)
    print(f"{n}/{n} dashboard API tests passed.")
