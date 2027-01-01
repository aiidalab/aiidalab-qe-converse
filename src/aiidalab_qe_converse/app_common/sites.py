"""Resolve the workflows' kind-name plus one-based-index site labels."""


def site_index_from_label(structure, label: str) -> int | None:
    """Return the matching site index, rejecting ambiguous workflow labels."""
    matches = [index for index, site in enumerate(structure.sites) if f"{site.kind_name}{index + 1}" == label]
    if len(matches) > 1:
        raise ValueError(f"Ambiguous workflow site label: {label}")
    return matches[0] if matches else None


def validate_site_labels(structure) -> None:
    """Prevent workflows from overwriting results with duplicate site labels."""
    labels = [f"{site.kind_name}{index + 1}" for index, site in enumerate(structure.sites)]
    if len(labels) != len(set(labels)):
        raise ValueError("This structure produces duplicate Converse site labels; rename its tagged kinds.")
