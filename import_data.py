
import pandas as pd
from neo4j import GraphDatabase

# =====================================
# 1. Neo4j Connection
# =====================================

URI = "bolt://127.0.0.1:7687"
USERNAME = "neo4j"
PASSWORD = ""

CSV_FILE = "food2_clean.csv"


# =====================================
# 2. Convert CSV text to list
# =====================================

def parse_list(value):
    if pd.isna(value):
        return []

    value = str(value).strip()

    if not value or value == "[]":
        return []

    # Remove square brackets
    value = value.strip("[]")

    if not value:
        return []

    # Split items by comma
    return [
        item.strip().strip("'\"")
        for item in value.split(",")
        if item.strip()
    ]


# =====================================
# 3. Import Data
# =====================================

def import_data():

    df = pd.read_csv(CSV_FILE)

    print("Total rows:", len(df))

    driver = GraphDatabase.driver(
        URI,
        auth=(USERNAME, PASSWORD)
    )

    try:
        driver.verify_connectivity()
        print("Connected to Neo4j successfully!")

        with driver.session() as session:

            for _, row in df.iterrows():

                menu = str(row["menu"]).strip()
                method = str(row["method"]).strip()

                ingredients = parse_list(row["ingredients"])
                addons = parse_list(row["addon"])

                query = """
                MERGE (m:MENU {name: $menu})

                MERGE (method:METHOD {name: $method})
                MERGE (m)-[:COOKED_BY]->(method)

                WITH m

                FOREACH (ingredient_name IN $ingredients |
                    MERGE (i:INGREDIENT {name: ingredient_name})
                    MERGE (i)-[:USED_IN]->(m)
                )

                FOREACH (addon_name IN $addons |
                    MERGE (a:ADDON {name: addon_name})
                    MERGE (a)-[:ADDED_TO]->(m)
                )
                """

                session.run(
                    query,
                    menu=menu,
                    method=method,
                    ingredients=ingredients,
                    addons=addons
                ).consume()

        print("================================")
        print("Import completed successfully!")
        print("Total menus imported:", len(df))
        print("================================")

    except Exception as e:
        print("Import failed:", e)

    finally:
        driver.close()


# =====================================
# 4. Run
# =====================================

if __name__ == "__main__":
    import_data()
