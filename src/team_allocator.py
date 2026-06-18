"""Greedy team allocation algorithm.

The allocator keeps students inside their original tutorial group, then forms
teams using a deterministic greedy heuristic:

1. Split each tutorial group into CGPA layers.
2. Within each layer, process common schools first.
3. Place each student into the available team that best improves size, gender,
   and school diversity. CGPA balance is handled by the layer ordering.
"""

TEAM_SIZE = 5


def allocate_students(students, team_size=TEAM_SIZE):
    """Assign students to teams and return ``(assigned_students, teams)``.

    ``assigned_students`` is a flat list of student dictionaries with
    ``Team Assigned`` added. ``teams`` maps each tutorial group to its team
    dictionaries.
    """
    tutorial_groups = _group_by_tutorial(students)
    all_teams = {}
    assigned_students = []

    for tutorial_group in sorted(tutorial_groups, key=_tutorial_sort_key):
        group_students = [
            dict(student) for student in tutorial_groups[tutorial_group]
        ]
        teams = _allocate_tutorial_group(
            tutorial_group, group_students, team_size
        )
        all_teams[tutorial_group] = teams

        for team in teams:
            for student in team["students"]:
                student["Team Assigned"] = team["id"]
                assigned_students.append(student)

    return assigned_students, all_teams


def main():
    """Command-line entry point for regenerating data/output.csv."""
    try:
        from .data_loader import load_students, write_assigned_students
    except ImportError:
        from data_loader import load_students, write_assigned_students

    input_path = "data/records.csv"
    output_path = "data/output.csv"
    students = load_students(input_path)
    assigned_students, _ = allocate_students(students)
    write_assigned_students(assigned_students, output_path)
    print("Wrote {} assigned students to {}".format(len(assigned_students), output_path))


def _allocate_tutorial_group(tutorial_group, students, team_size):
    if not students:
        return []

    teams = _create_empty_teams(tutorial_group, len(students), team_size)
    sorted_by_cgpa = sorted(
        students,
        key=lambda student: (
            student["CGPA"],
            _student_id_sort_key(student["Student ID"]),
        ),
        reverse=True,
    )

    top_layer, middle_layer, bottom_layer = _split_cgpa_layers(
        sorted_by_cgpa, len(teams), team_size
    )

    _insert_students(top_layer, teams)
    _insert_students(bottom_layer, teams)
    _insert_students(middle_layer, teams)

    return sorted(teams, key=lambda team: team["id"])


def _create_empty_teams(tutorial_group, student_count, team_size):
    team_count = (student_count + team_size - 1) // team_size
    remainder = student_count % team_size
    teams = []

    for index in range(team_count):
        capacity = team_size
        if remainder and index == team_count - 1:
            capacity = remainder

        teams.append(
            {
                "id": index + 1,
                "tutorial_group": tutorial_group,
                "capacity": capacity,
                "students": [],
                "gender_score": 0,
                "cgpa_total": 0.0,
            }
        )

    return teams


def _split_cgpa_layers(sorted_students, team_count, team_size):
    """Return high, middle, and low CGPA layers.

    For a normal 50-student tutorial group, this produces top 10 and bottom 10
    layers, matching the original notebook. For smaller/uneven groups, it
    scales down safely.
    """
    student_count = len(sorted_students)
    layer_size = min(team_count, student_count // 3)

    if student_count >= team_size * 2:
        layer_size = min(team_count, team_size * 2)

    if layer_size == 0:
        return [], sorted_students, []

    top_layer = sorted_students[:layer_size]
    bottom_layer = sorted_students[-layer_size:]
    middle_layer = sorted_students[layer_size:-layer_size]

    return top_layer, middle_layer, bottom_layer


def _insert_students(student_layer, teams):
    for gender_group in _split_and_sort_by_gender(student_layer):
        for student in gender_group:
            target_team = _choose_team(student, teams)
            _add_student_to_team(student, target_team)


def _split_and_sort_by_gender(students):
    grouped = {"Male": [], "Female": []}
    other_genders = {}

    for student in students:
        gender = student["Gender"]
        if gender in grouped:
            grouped[gender].append(student)
        else:
            if gender not in other_genders:
                other_genders[gender] = []
            other_genders[gender].append(student)

    sorted_groups = []
    for gender in ["Male", "Female"] + sorted(other_genders):
        gender_students = grouped.get(gender, other_genders.get(gender, []))
        if not gender_students:
            continue
        school_frequency = _count_values(gender_students, "School")
        gender_students.sort(
            key=lambda student: (
                school_frequency[student["School"]],
                student["School"],
                _student_id_sort_key(student["Student ID"]),
            ),
            reverse=True,
        )
        sorted_groups.append(gender_students)

    return sorted_groups


def _choose_team(student, teams):
    available_teams = [
        team for team in teams if len(team["students"]) < team["capacity"]
    ]
    gender_value = _gender_value(student["Gender"])

    return min(
        available_teams,
        key=lambda team: (
            len(team["students"]),
            team["gender_score"] * gender_value,
            _same_school_count(team, student["School"]),
            team["id"],
        ),
    )


def _add_student_to_team(student, team):
    team["students"].append(student)
    team["gender_score"] += _gender_value(student["Gender"])
    team["cgpa_total"] += student["CGPA"]


def _same_school_count(team, school):
    return sum(1 for student in team["students"] if student["School"] == school)


def _gender_value(gender):
    if gender == "Male":
        return 1
    if gender == "Female":
        return -1
    return 0


def _count_values(students, column_name):
    counts = {}
    for student in students:
        value = student[column_name]
        counts[value] = counts.get(value, 0) + 1
    return counts


def _group_by_tutorial(students):
    tutorial_groups = {}
    for student in students:
        tutorial_group = student["Tutorial Group"]
        if tutorial_group not in tutorial_groups:
            tutorial_groups[tutorial_group] = []
        tutorial_groups[tutorial_group].append(student)
    return tutorial_groups


def _tutorial_sort_key(tutorial_group):
    prefix, number = tutorial_group.split("-", 1)
    try:
        return prefix, int(number)
    except ValueError:
        return prefix, number


def _student_id_sort_key(student_id):
    return student_id


if __name__ == "__main__":
    main()
