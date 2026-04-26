"""Tests for presets and templates."""

import pytest

from fileflow.templates import generate_preset, list_presets


class TestTemplates:
    def test_list_presets(self):
        presets = list_presets()
        assert "developer" in presets
        assert "designer" in presets
        assert "writer" in presets
        assert "photos" in presets

    def test_generate_preset_developer(self, tmp_path):
        out = tmp_path / "rules.yml"
        content = generate_preset("developer", output_path=out)
        assert out.exists()
        assert "Images & Screenshots" in content
        assert "Archives" in content

    def test_generate_preset_unknown(self):
        with pytest.raises(ValueError):
            generate_preset("nonexistent")
