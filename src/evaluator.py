"""Evaluation metrics for allocated teams."""


def evaluate_teams(teams_by_tutorial_group):
    """Return one metric dictionary per team."""
    results = []

    for tutorial_group in sorted(
        teams_by_tutorial_group, key=_tutorial_sort_key
    ):
        teams = teams_by_tutorial_group[tutorial_group]
        for team in sorted(teams, key=lambda item: item["id"]):
            students = team["students"]
            gender_metrics = gender_balance(students)
            school_metrics = school_diversity(students)
            cgpa_metrics = cgpa_variance(students)

            results.append(
                {
                    "Tutorial Group": tutorial_group,
                    "Team Assigned": team["id"],
                    "Team Size": len(students),
                    "Male Count": gender_metrics["Male Count"],
                    "Female Count": gender_metrics["Female Count"],
                    "Gender Max Share": gender_metrics["Max Share"],
                    "Unique Schools": school_metrics["Unique Schools"],
                    "School Max Share": school_metrics["Max Share"],
                    "CGPA Mean": cgpa_metrics["Mean"],
                    "CGPA Variance": cgpa_metrics["Variance"],
                }
            )

    return results


def gender_balance(students):
    """Measure gender distribution balance for one team."""
    total = len(students)
    counts = _count_values(students, "Gender")
    male_count = counts.get("Male", 0)
    female_count = counts.get("Female", 0)

    return {
        "Male Count": male_count,
        "Female Count": female_count,
        "Max Share": _max_share(counts, total),
        "Imbalance": abs(male_count - female_count),
    }


def school_diversity(students):
    """Measure school diversity for one team."""
    total = len(students)
    counts = _count_values(students, "School")

    return {
        "Unique Schools": len(counts),
        "Max Share": _max_share(counts, total),
        "School Counts": counts,
    }


def cgpa_variance(students):
    """Return mean and population variance of CGPA for one team."""
    total = len(students)
    if total == 0:
        return {"Mean": 0.0, "Variance": 0.0}

    mean = sum(student["CGPA"] for student in students) / total
    variance = (
        sum((student["CGPA"] - mean) ** 2 for student in students) / total
    )

    return {"Mean": mean, "Variance": variance}


def summarize_metrics(team_metrics):
    """Return simple project-level summary values for notebook display."""
    if not team_metrics:
        return {}

    team_count = len(team_metrics)

    return {
        "Teams": team_count,
        "Average Gender Max Share": _average(
            metric["Gender Max Share"] for metric in team_metrics
        ),
        "Average Unique Schools": _average(
            metric["Unique Schools"] for metric in team_metrics
        ),
        "Average School Max Share": _average(
            metric["School Max Share"] for metric in team_metrics
        ),
        "Average CGPA Variance": _average(
            metric["CGPA Variance"] for metric in team_metrics
        ),
    }


def _count_values(students, column_name):
    counts = {}
    for student in students:
        value = student[column_name]
        counts[value] = counts.get(value, 0) + 1
    return counts


def _max_share(counts, total):
    if total == 0 or not counts:
        return 0.0
    return max(counts.values()) / total


def _average(values):
    values = list(values)
    if not values:
        return 0.0
    return sum(values) / len(values)


def _tutorial_sort_key(tutorial_group):
    prefix, number = tutorial_group.split("-", 1)
    try:
        return prefix, int(number)
    except ValueError:
        return prefix, number
