"""Seeded-violation tests for optional formal_verification receipts on results."""
import pytest

from test_validate import add_result, codes, edit, repo, validate  # noqa: F401

COMMIT = "dfb137bf1997e9b6ba1ee612df46cea4e6fb566d"


def valid_fv():
    return {
        "prover": "lean4",
        "toolchain": "leanprover/lean4:v4.29.0",
        "repository": "https://github.com/example/proof-repo",
        "commit_sha": COMMIT,
        "theorems": ["Example.main_theorem"],
        "axioms": ["propext", "Classical.choice", "Quot.sound"],
        "standard_axioms_only": True,
        "registry_id": "PALOMAR-2026-12-14-000050",
        "registry_url": "https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-14-000050&version=1",
    }


def test_formal_verification_valid_receipt_passes(repo):
    add_result(repo)
    edit(repo, "results/RES-0001.yaml", lambda d: d["reproduction"].__setitem__("formal_verification", valid_fv()))
    assert codes(repo) == set()


def test_formal_verification_remains_optional(repo):
    add_result(repo)
    assert codes(repo) == set()


@pytest.mark.parametrize("bad_axiom", ["sorryAx", "Lean.ofReduceBool", "Lean.trustCompiler", "MyCustomAxiom"])
def test_formal_verification_rejects_nonstandard_lean4_axiom(repo, bad_axiom):
    add_result(repo)

    def mutate(d):
        fv = valid_fv()
        fv["axioms"] = ["propext", bad_axiom]
        d["reproduction"]["formal_verification"] = fv

    edit(repo, "results/RES-0001.yaml", mutate)
    assert "FORMAL" in codes(repo)


def test_formal_verification_allows_nonstandard_axiom_when_declared_false(repo):
    add_result(repo)

    def mutate(d):
        fv = valid_fv()
        fv["standard_axioms_only"] = False
        fv["axioms"] = ["propext", "Lean.ofReduceBool"]
        d["reproduction"]["formal_verification"] = fv

    edit(repo, "results/RES-0001.yaml", mutate)
    assert codes(repo) == set()


def test_formal_verification_rejects_bad_commit_sha(repo):
    add_result(repo)

    def mutate(d):
        fv = valid_fv()
        fv["commit_sha"] = "not-a-40-char-sha"
        d["reproduction"]["formal_verification"] = fv

    edit(repo, "results/RES-0001.yaml", mutate)
    assert "SCHEMA" in codes(repo)


def test_formal_verification_rejects_malformed_palomar_id(repo):
    add_result(repo)

    def mutate(d):
        fv = valid_fv()
        fv["registry_id"] = "PALOMAR-2026-12-14-42"
        d["reproduction"]["formal_verification"] = fv

    edit(repo, "results/RES-0001.yaml", mutate)
    assert "FORMAL" in codes(repo)


def test_formal_verification_rejects_non_https_registry_url(repo):
    add_result(repo)

    def mutate(d):
        fv = valid_fv()
        fv["registry_url"] = "http://palomar-registry.org/entry.html?id=PALOMAR-2026-12-14-000050"
        d["reproduction"]["formal_verification"] = fv

    edit(repo, "results/RES-0001.yaml", mutate)
    assert "SCHEMA" in codes(repo)


@pytest.mark.parametrize("field, value, path", [
    ("toolchain", "   ", "toolchain"),
    ("repository", "\t\n", "repository"),
    ("theorems", ["Example.t", "\u00a0"], "theorems/1"),
    ("axioms", ["propext", " "], "axioms/1"),
])
def test_receipt_rejects_blank_text_at_the_source_field(repo, field, value, path):
    add_result(repo)
    fv = valid_fv()
    fv[field] = value
    edit(repo, "results/RES-0001.yaml",
         lambda d: d["reproduction"].update(formal_verification=fv))
    finding, = validate(repo)
    assert (finding.code, finding.path) == ("SCHEMA", "results/RES-0001.yaml")
    assert finding.message.startswith(f"reproduction/formal_verification/{path}:")


@pytest.mark.parametrize(("assurance", "theorems", "axioms", "expected"), [
    (True, None, None, {"SCHEMA"}),
    (True, ["Example.t"], None, {"SCHEMA"}),
    (True, None, [], {"SCHEMA"}),
    (True, [], [], {"SCHEMA"}),
    (True, ["Example.t"], [], set()),
    (True, ["Example.t"], ["propext"], set()),
    (False, None, None, set()),
    (True, [" "], [], {"SCHEMA"}),
])
def test_receipt_assurance(repo, assurance, theorems, axioms, expected):
    add_result(repo)
    fv = valid_fv()
    fv["standard_axioms_only"] = assurance
    for key, value in (("theorems", theorems), ("axioms", axioms)):
        if value is None:
            fv.pop(key)
        else:
            fv[key] = value
    edit(repo, "results/RES-0001.yaml",
         lambda d: d["reproduction"].update(formal_verification=fv))
    assert codes(repo) == expected


@pytest.mark.parametrize("field", ["commit_sha", "registry_id", "registry_url", "ci_run"])
def test_receipt_rejects_trailing_newlines(repo, field):
    add_result(repo)
    fv = valid_fv()
    fv["ci_run"] = "https://example.org/runs/42"
    if field == "registry_id":
        fv["registry_id"] = "LOCAL-123"
        fv.pop("registry_url")
    fv[field] += "\n"
    edit(repo, "results/RES-0001.yaml",
         lambda d: d["reproduction"].update(formal_verification=fv))
    assert codes(repo) == {"SCHEMA"}


def test_receipt_allows_ci_run_without_registration(repo):
    add_result(repo)
    fv = valid_fv()
    fv.pop("registry_id")
    fv.pop("registry_url")
    fv["ci_run"] = "https://example.org/runs/42"
    edit(repo, "results/RES-0001.yaml",
         lambda d: d["reproduction"].update(formal_verification=fv))
    assert codes(repo) == set()
