"""The Connection page creates a connection the contract accepts and can test."""

from __future__ import annotations

from pathlib import Path

import yaml

from handlers.actions import test_discogs_connection as run_connection_test

ROOT = Path(__file__).resolve().parents[1]


def _load(path: str) -> dict:
    return yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))


def _connection_form() -> dict:
    """The form the manifest really shows, not just a file in the repository."""
    forms = []
    for page in _load("ui/ui_manifest.yaml")["pages"]:
        for component in _load(f"ui/{page['ref']}")["components"]:
            body = _load(f"ui/pages/{component['ref']}") if "ref" in component else component
            if body["type"] == "connection_form":
                forms.append(body)
    assert len(forms) == 1
    return forms[0]


def test_the_form_saves_only_fields_the_connection_type_declares() -> None:
    form = _connection_form()
    (contract,) = _load("contracts/connection_types.yaml")["connection_types"]
    config = set(form["data"]["config_fields"])
    secrets = set(form["data"]["secret_fields"])

    assert form["data"]["connection_type"] == contract["connection_type_id"]
    assert config <= set(contract["config_schema"]["properties"])
    assert secrets == set(contract["secret_schema"]["properties"])
    assert {field["path"] for field in form["fields"]} == config | secrets | {"display_name"}


def test_the_token_is_typed_into_a_secret_field() -> None:
    (token,) = [f for f in _connection_form()["fields"] if f["path"] == "user_token"]

    assert token["widget"] == "secret"


def test_the_test_button_calls_a_declared_action() -> None:
    actions = {row["action_id"] for row in _load("ui/actions/actions.yaml")["actions"]}

    assert _connection_form()["data"]["test_action"] in actions


def test_a_connection_without_a_stored_token_says_so() -> None:
    result = run_connection_test({"connection": {"connection_config": {}}, "secrets": {}})

    assert result["result"]["authenticated"] is False
    assert "stores no Discogs token" in result["result"]["message"]
