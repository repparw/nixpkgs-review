from __future__ import annotations

from unittest.mock import patch

import pytest

from nixpkgs_review.report import _get_nix_log_args


@pytest.mark.parametrize(
    "url",
    [
        "https://cache.nixos.org",
        "https://cache.nixos.org/",
        "https://cache.nixos.org//",
        "http://cache.nixos.org/?priority=40",
    ],
)
def test_log_substituters(url: str) -> None:
    others = "file:///cache/ https://cache.nixos.org.example/"
    with patch(
        "nixpkgs_review.report.get_nix_config",
        return_value={"substituters": f"{url}  {others}"},
    ):
        assert _get_nix_log_args() == ["--option", "substituters", others]
    with patch(
        "nixpkgs_review.report.get_nix_config", return_value={"substituters": url}
    ):
        assert _get_nix_log_args() == ["--option", "substituters", ""]
