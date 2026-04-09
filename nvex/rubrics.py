QA_RUBRIC = [
    {
        "name": "brief-adherence",
        "prompt": "Does the clip satisfy the stated brief and shot description?",
    },
    {
        "name": "visual-consistency",
        "prompt": "Are subject identity, lighting, and scene details consistent?",
    },
    {
        "name": "motion-quality",
        "prompt": "Is motion smooth and free from major blur or temporal artifacts?",
    },
    {
        "name": "camera-intent",
        "prompt": "Does the camera move and frame the subject as requested?",
    },
]

RUBRIC_TEXT = "\n".join(f"- {item['name']}: {item['prompt']}" for item in QA_RUBRIC)
