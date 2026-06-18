# SC1003 Team Allocation Simulator

## Project Overview

This NTU SC1003 mini project assigns 6,000 students into project teams of 5
within their own tutorial groups. The allocator aims to improve:

- school diversity
- gender balance
- CGPA balance

The project is structured so that computation is handled by reusable Python
modules, while visualizations and project explanation are documented here. This
avoids relying on Jupyter image rendering across VS Code, GitHub, and grading
machines.

## Portfolio Highlights

- Refactored a notebook-based class project into a modular Python codebase.
- Uses only the Python standard library, matching SC1003 constraints.
- Handles 6,000 student records and produces deterministic team assignments.
- Separates computation (`src/`, notebook) from presentation (`README.md`,
  `assets/`).

## Project Structure

```text
SC1003-Team-Allocation-Simulator/
├── src/
│   ├── team_allocator.py
│   ├── data_loader.py
│   └── evaluator.py
├── notebooks/
│   └── main.ipynb
├── data/
│   ├── records.csv
│   └── output.csv
├── assets/
├── docs/
├── README.md
├── requirements.txt
└── .gitignore
```

## Data Description

The input file is `data/records.csv`.

It contains 6,000 student records with these fields:

- `Tutorial Group`
- `Student ID`
- `School`
- `Name`
- `Gender`
- `CGPA`

Students must only be assigned to teams within the same tutorial group.

## Algorithm Explanation

The allocation algorithm in `src/team_allocator.py` uses a deterministic greedy
heuristic:

1. Group students by tutorial group.
2. Sort each tutorial group by CGPA.
3. Split students into high, middle, and low CGPA layers.
4. Insert high and low CGPA students first so academic strength is spread out.
5. Within each layer, process students by gender and school frequency.
6. Place each student into the best available team using team size, gender
   balance, and school diversity as tie-breakers.

This method does not guarantee a mathematically optimal solution, but it is
fast, explainable, deterministic, and suitable for the SC1003 project scope.

## Output Description

The generated output file is `data/output.csv`.

It keeps the original student fields and adds:

```text
Team Assigned
```

Expected output properties:

- 6,000 output rows
- every student has a `Team Assigned` value
- students remain within their original tutorial group
- teams are generated in groups of 5 for the provided dataset

## Visualization Results

Visualizations are stored in `assets/` and documented here instead of being
rendered inside the notebook.

### Fig 1: Gender Distribution

Path: `assets/gender.jpg`

![Gender Distribution](assets/gender.jpg)

### Fig 2: School Distribution

Path: `assets/School_distribution.jpg`

![School Distribution](assets/School_distribution.jpg)

### Fig 3: CGPA Variance

Path: `assets/CGPA_Variance.jpg`

![CGPA Variance](assets/CGPA_Variance.jpg)

### Generated Plot: Gender Max Share

Path: `assets/generated_gender_max_share.svg`

![Generated Gender Max Share](assets/generated_gender_max_share.svg)

### Generated Plot: School Max Share

Path: `assets/generated_school_max_share.svg`

![Generated School Max Share](assets/generated_school_max_share.svg)

### Generated Plot: CGPA Variance

Path: `assets/generated_cgpa_variance.svg`

![Generated CGPA Variance](assets/generated_cgpa_variance.svg)

## Evaluation Metrics

Evaluation logic is implemented in `src/evaluator.py`.

The project measures:

- gender max share per team
- unique schools per team
- school max share per team
- CGPA mean per team
- CGPA variance per team

These metrics are computed when running `notebooks/main.ipynb`.

## How To Run

From the project root:

```bash
python src/team_allocator.py
```

This regenerates:

```text
data/output.csv
```

You can also open and run:

```text
notebooks/main.ipynb
```

The notebook is intentionally execution-only:

1. load data
2. run allocation
3. evaluate results
4. validate and preview `data/output.csv`

## Requirements

No external Python packages are required. The project uses only the Python
standard library.
