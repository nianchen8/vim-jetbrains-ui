"""External JetBrains-to-Vim mapping catalog."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .model import ConversionError


PACKAGE_ROOT = Path(__file__).resolve().parent
DEFAULT_MAPPING_RESOURCE = PACKAGE_ROOT / "data" / "mappings.json"


@dataclass(frozen=True)
class Role:
    keys: tuple[str, ...]
    groups: tuple[str, ...]


@dataclass(frozen=True)
class MappingCatalog:
    roles: dict[str, Role]
    group_links: dict[str, str]
    external_group_links: dict[str, str] = field(default_factory=dict)

    @property
    def all_group_links(self) -> dict[str, str]:
        return {**self.group_links, **self.external_group_links}


def load_mappings(
    path: Path = DEFAULT_MAPPING_RESOURCE,
    profiles: tuple[str, ...] = (),
) -> MappingCatalog:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ConversionError(f"cannot load mapping catalog {path}: {error}") from error

    if data.get("version") != 1:
        raise ConversionError(f"unsupported mapping catalog version in {path}")

    roles: dict[str, Role] = {}
    for name, entry in data.get("roles", {}).items():
        keys = tuple(entry.get("keys", []))
        groups = tuple(entry.get("groups", []))
        if not keys or not groups:
            raise ConversionError(f"mapping role {name!r} must define keys and groups")
        roles[name] = Role(keys=keys, groups=groups)

    group_links = dict(data.get("group_links", {}))
    external_group_links: dict[str, str] = {}
    profile_data = data.get("profiles", {})
    for profile_name in profiles:
        profile_entry = profile_data.get(profile_name)
        if profile_entry is None:
            raise ConversionError(f"unknown mapping profile {profile_name!r}")
        external = profile_entry.get("external", False)
        if not isinstance(external, bool):
            raise ConversionError(
                f"mapping profile {profile_name!r} external must be a boolean"
            )
        target = external_group_links if external else group_links
        target.update(profile_entry.get("group_links", {}))

    for links in (group_links, external_group_links):
        for group, role_name in links.items():
            if role_name not in roles:
                raise ConversionError(
                    f"group link {group!r} refers to unknown role {role_name!r}"
                )

    if not roles:
        raise ConversionError(f"mapping catalog {path} contains no roles")
    return MappingCatalog(
        roles=roles,
        group_links=group_links,
        external_group_links=external_group_links,
    )
