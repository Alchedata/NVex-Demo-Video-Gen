from __future__ import annotations

from collections import defaultdict

from nvex.models import ReferenceAsset, Storyboard


def assign_references(
    storyboard: Storyboard,
    references: list[ReferenceAsset],
) -> dict[str, list[str]]:
    assignments: dict[str, list[str]] = defaultdict(list)
    if not references:
        return {}

    for index, shot in enumerate(storyboard.shots):
        reference = references[index % len(references)]
        assignments[shot.shot_id].append(reference.uri)
    return dict(assignments)
