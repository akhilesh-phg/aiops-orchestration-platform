"""Runtime theming engine — CSS variable-based customer branding."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class CustomerTheme:
    primary_color: str = "#1E40AF"
    secondary_color: str = "#64748B"
    accent_color: str = "#0EA5E9"
    neutral_scale: str = "slate"
    font_family: str = "Inter, system-ui, sans-serif"
    font_family_mono: str = "JetBrains Mono, ui-monospace, monospace"
    font_size: str = "16px"
    logo_url: str = ""
    favicon_url: str = ""
    border_radius: str = "8px"
    spacing: str = "default"
    dark_mode: bool = False
    custom_css: str = ""

    def to_css_variables(self) -> dict[str, str]:
        return {
            "--primary": self.primary_color,
            "--secondary": self.secondary_color,
            "--accent": self.accent_color,
            "--font-sans": self.font_family,
            "--font-mono": self.font_family_mono,
            "--font-size-base": self.font_size,
            "--radius": self.border_radius,
            "--spacing-scale": self.spacing,
        }

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ThemePreset:
    id: str
    name: str
    theme: CustomerTheme


DEFAULT_THEME = CustomerTheme()

PRESETS = [
    ThemePreset("default", "AIOps Default", DEFAULT_THEME),
    ThemePreset(
        "enterprise-blue",
        "Enterprise Blue",
        CustomerTheme(primary_color="#1E3A8A", accent_color="#2563EB"),
    ),
    ThemePreset(
        "healthcare",
        "Healthcare",
        CustomerTheme(primary_color="#0F766E", accent_color="#14B8A6", neutral_scale="zinc"),
    ),
]


class ThemeService:
    """Manages per-customer theme configuration."""

    def __init__(self, theme: CustomerTheme | None = None) -> None:
        self._theme = theme or DEFAULT_THEME

    @property
    def theme(self) -> CustomerTheme:
        return self._theme

    def update(self, updates: dict[str, Any]) -> CustomerTheme:
        data = self._theme.to_dict()
        field_map = {
            "primaryColor": "primary_color",
            "secondaryColor": "secondary_color",
            "accentColor": "accent_color",
            "neutralScale": "neutral_scale",
            "fontFamily": "font_family",
            "fontFamilyMono": "font_family_mono",
            "fontSize": "font_size",
            "logoUrl": "logo_url",
            "faviconUrl": "favicon_url",
            "borderRadius": "border_radius",
            "darkMode": "dark_mode",
            "customCSS": "custom_css",
        }
        for key, value in updates.items():
            attr = field_map.get(key, key)
            if attr in data:
                data[attr] = value
        self._theme = CustomerTheme(**{k: data[k] for k in data})
        return self._theme

    def get_css_injection(self) -> str:
        vars_css = "; ".join(f"{k}: {v}" for k, v in self._theme.to_css_variables().items())
        base = f":root {{ {vars_css}; }}"
        if self._theme.custom_css:
            return f"{base}\n{self._theme.custom_css}"
        return base

    def list_presets(self) -> list[dict[str, Any]]:
        return [{"id": p.id, "name": p.name, "theme": p.theme.to_dict()} for p in PRESETS]
