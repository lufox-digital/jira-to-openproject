# Copyright (c) 2026 Lufox Digital GmbH
# SPDX-License-Identifier: MIT

"""Verify that a basic-auth connection wraps the Jira session once."""

import types
from unittest.mock import MagicMock, patch

import requests

from src.infrastructure.jira.jira_client import JiraClient


def test_basic_auth_connection_counts_each_request_once():
    reply = requests.Response()
    reply.status_code = 200
    jira = MagicMock()
    send = MagicMock(return_value=reply)
    jira._session.request = send
    jira_class = MagicMock(side_effect=[RuntimeError("token refused"), jira])
    config = MagicMock()
    config.jira_config = {"url": "https://jira.local", "username": "user", "api_token": "token", "verify_ssl": True}

    with (
        patch("src.infrastructure.jira.jira_client.config", config),
        patch(
            "src.infrastructure.jira.jira_client._import_real_jira_module",
            return_value=types.SimpleNamespace(JIRA=jira_class),
        ),
    ):
        client = JiraClient()

    assert "basic_auth" in jira_class.call_args.kwargs
    assert jira._session.request("GET", "https://jira.local/rest/api/2/myself") is reply
    assert client.request_count == 1
    send.assert_called_once()
