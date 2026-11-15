"""Backward-compatible public imports for icls2vim."""

from .api import (
    DEFAULT_OVERLAYS,
    DEFAULT_PARENT_RESOURCE,
    apply_bundled_overlays,
    convert_file,
    display_path,
)
from .cli import main, parse_args
from .colors import (
    XTERM_PALETTE,
    color_luminance,
    nearest_xterm,
    parse_color,
    solid,
)
from .mapping import DEFAULT_MAPPING_RESOURCE, MappingCatalog, Role, load_mappings
from .model import (
    AttributeEntry,
    ConversionError,
    ConversionReport,
    Rgba,
    Scheme,
    TextStyle,
)
from .render import (
    gui_flags,
    highlight_from_style,
    highlight_line,
    make_vim_name,
    render_theme,
    resolve_role_styles,
)
from .schemes import (
    load_schemes,
    lookup_attribute,
    lookup_color,
    parse_attribute_overlay,
    parse_int,
    parse_scheme_element,
    parse_scheme_file,
    parse_text_style,
    resolve_chain,
)


__all__ = [
    "AttributeEntry",
    "ConversionError",
    "ConversionReport",
    "DEFAULT_MAPPING_RESOURCE",
    "DEFAULT_OVERLAYS",
    "DEFAULT_PARENT_RESOURCE",
    "MappingCatalog",
    "Rgba",
    "Role",
    "Scheme",
    "TextStyle",
    "XTERM_PALETTE",
    "color_luminance",
    "apply_bundled_overlays",
    "convert_file",
    "display_path",
    "gui_flags",
    "highlight_from_style",
    "highlight_line",
    "load_mappings",
    "load_schemes",
    "lookup_attribute",
    "lookup_color",
    "main",
    "make_vim_name",
    "nearest_xterm",
    "parse_args",
    "parse_attribute_overlay",
    "parse_color",
    "parse_int",
    "parse_scheme_element",
    "parse_scheme_file",
    "parse_text_style",
    "render_theme",
    "resolve_chain",
    "resolve_role_styles",
    "solid",
]
