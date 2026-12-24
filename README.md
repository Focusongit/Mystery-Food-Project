# 🍜 Mystery Food

*"eat arai dee na?"* A web app that picks a random Thai menu from a Neo4j graph database, so you don't have to decide what to eat.

## Features

- 🎰 Slot-machine style random menu
- 🙅‍♀️ **Mai-Ao** (I don't want...): exclude menus by their add-on items
- 🍳 Shows the menu name, two of its main ingredients, and the cooking method

## Tech Stack

Python, Streamlit, Neo4j, Cypher, Pandas

## Graph Model

```mermaid
graph LR
  I[INGREDIENT] -->|USED_IN| M[MENU]
  A[ADDON] -->|ADDED_TO| M
  M -->|COOKED_BY| C[METHOD]
```

The dataset in `food2_clean.csv` contains 323 menus, with columns `menu`, `ingredients`, `method`, and `addon`. Importing it produces:

| Node | Count |
|---|---|
| MENU | 323 |
| INGREDIENT | 140 |
| ADDON | 258 |
| METHOD | 10 |
| **Total nodes** | **731** |
| **Total relationships** | **3,093** |

## Graph vs. Relational Database

We benchmarked Neo4j against a relational database. SQL was faster for simple queries, while Neo4j was better suited to complex relationships.

## Project Structure

| File | Description |
|---|---|
| `app.py` | Streamlit web app |
| `import-data.py` | Imports the CSV into Neo4j |
| `ui_config.py` | Emoji mapping for ingredients and methods |
| `food2_clean.csv` | Cleaned menu dataset |

## Getting Started

1. Clone the repository

   ```bash
   git clone https://github.com/Focusongit/Mystery-Food-Project.git
   cd Mystery-Food-Project
   ```

2. Install the dependencies

   ```bash
   pip install streamlit neo4j pandas
   ```

3. Create and start a local database in Neo4j Desktop (`bolt://127.0.0.1:7687`).

4. Set `USERNAME` and `PASSWORD` in both `import-data.py` and `app.py` to match your database.

5. Import the data

   ```bash
   python import-data.py
   ```

6. Run the app and open http://localhost:8501

   ```bash
   streamlit run app.py
   ```

## Team

Developed as a team project in 2026.
