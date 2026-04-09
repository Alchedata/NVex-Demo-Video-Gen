from __future__ import annotations

from collections import defaultdict

from nvex.models import FailureCluster, QAResult, TrainingExample


def cluster_failures(results: list[QAResult]) -> list[FailureCluster]:
    grouped: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for result in results:
        for finding in result.findings:
            grouped[finding.category].append((result.shot_id, finding.description))

    clusters: list[FailureCluster] = []
    for category, entries in grouped.items():
        if not entries:
            continue
        shot_ids = [shot_id for shot_id, _ in entries]
        clusters.append(
            FailureCluster(
                label=category,
                shot_ids=shot_ids,
                categories=[category],
                representative_issue=entries[0][1],
            )
        )
    return clusters


def generate_targeted_data(clusters: list[FailureCluster]) -> list[TrainingExample]:
    examples: list[TrainingExample] = []
    for cluster in clusters:
        prompt_seed = cluster.label.replace("-", " ")
        for index in range(1, 6):
            examples.append(
                TrainingExample(
                    cluster_label=cluster.label,
                    prompt=f"Portrait reel with {prompt_seed}, variation {index}",
                    target_outcome=f"Improve output robustness against {prompt_seed}",
                )
            )
    return examples
