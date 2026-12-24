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

## How to Run

### 1. Install requirements

Make sure Python is installed, then clone the repository and install the libraries:

```bash
git clone https://github.com/Focusongit/Mystery-Food-Project.git
cd Mystery-Food-Project
pip install streamlit neo4j pandas
```

### 2. Set up the Neo4j database

- Open Neo4j Desktop
- Create a local database
- Set the username to `neo4j` and choose your own password
- Start the database and check that its status is **RUNNING**

### 3. Configure the connection

In both `import-data.py` and `app.py`, update:

```python
URI = "bolt://127.0.0.1:7687"
USERNAME = "neo4j"
PASSWORD = "your_password"
```

### 4. Import the data

Make sure `food2_clean.csv` is in the same folder, then run:

```bash
python import-data.py
```

### 5. Run the application

```bash
streamlit run app.py
```

The app opens automatically at http://localhost:8501

### 6. How to use

- Select the add-on items you don't want in **Mai-Ao**
- Click **Random Menu**
- The app generates a menu based on your preferences

### Notes

- Neo4j must be running
- If the connection fails, check the password and port (7687)
- If no menu appears, remove some filter options

##Team

Developed as a team project in 2026.
