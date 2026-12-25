from __future__ import annotations

from typing import TYPE_CHECKING

from nixpkgs_review.allow import AllowedFeatures
from nixpkgs_review.buildenv import Buildenv
from nixpkgs_review.nix import BuildConfig
from nixpkgs_review.review import list_packages
from nixpkgs_review.utils import current_system

from .conftest import real_nixpkgs

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


def test_check_meta_forces_lazy_metadata(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Expose just these derivations to listPackages.nix.
    monkeypatch.chdir(real_nixpkgs())
    (tmp_path / "default.nix").write_text("""
      { config, system }:
      let
        pkgs = import (builtins.getEnv "TEST_NIXPKGS_PATH") { inherit config system; };
        mk = meta: pkgs.stdenvNoCC.mkDerivation { name = "probe"; inherit meta; };
      in {
        inherit (pkgs) lib;
        good = mk {};
        invalid = mk { description = throw "bad meta"; };
        lazy = (mk {}) // { meta.description = throw "late bad meta"; };
      }
    """)
    system = current_system()
    with Buildenv(allow_aliases=False, extra_nixpkgs_config="{ }") as config:
        build = BuildConfig(AllowedFeatures([]), f"nixpkgs={tmp_path}", config)
        base = list_packages(build, {system})
        merged = list_packages(build, {system}, check_meta=True)
    assert {pkg.attr_path for pkg in base[system]} == {"good", "lazy"}
    assert {pkg.attr_path for pkg in merged[system]} == {"good"}
