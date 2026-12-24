import duckdb

con = duckdb.connect("mystery_food.db")

import pandas as pd

df = pd.read_csv(
    "food2.csv",
    encoding="utf-8-sig",
    on_bad_lines="skip"
)

df.to_csv("food2_clean.csv", index=False)

# -------------------------------
# Reset tables
# -------------------------------
con.execute("DROP TABLE IF EXISTS MENU_INGREDIENT;")
con.execute("DROP TABLE IF EXISTS MENU;")
con.execute("DROP TABLE IF EXISTS INGREDIENT;")
con.execute("DROP TABLE IF EXISTS METHOD;")
con.execute("DROP TABLE IF EXISTS MENU_ADDON;")
con.execute("DROP TABLE IF EXISTS ADDON;")
con.execute("DROP TABLE IF EXISTS raw_data;")
con.execute("DROP TABLE IF EXISTS raw_split;")

# -------------------------------
# 1. Load CSV
# -------------------------------

con.execute("""
CREATE TABLE raw_data AS 
SELECT * 
FROM read_csv(
    'food2_clean.csv',
    columns={
        'menu': 'VARCHAR',
        'ingredients': 'VARCHAR',
        'method': 'VARCHAR',
        'addon': 'VARCHAR'
    },
    delim=',',
    header=True
);
""")

print(con.execute("DESCRIBE raw_data").fetchall())

# -------------------------------
# 2. Split ingredient correctly
# (FIXED UNNEST ERROR HERE)
# -------------------------------
con.execute("""
CREATE TABLE raw_split AS
SELECT 
    r.menu,
    r.method,
    TRIM(
        REPLACE(
            REPLACE(
                REPLACE(
                    REPLACE(t.ingredient_item, '[', ''),
                ']', ''),
            '"', ''),
        '”', '')
    ) AS ingredient
FROM raw_data r
CROSS JOIN UNNEST(string_split(r.ingredients, ',')) AS t(ingredient_item);
""")

con.execute("""
CREATE TABLE raw_addon_split AS
SELECT 
    r.menu,
    TRIM(
        REPLACE(
            REPLACE(
                REPLACE(
                    REPLACE(t.addon_item, '[', ''),
                ']', ''),
            '"', ''),
        '”', '')
    ) AS addon
FROM raw_data r
CROSS JOIN UNNEST(string_split(r.addon, ',')) AS t(addon_item);
""")

# -------------------------------
# 3. Create tables
# -------------------------------
con.execute("""
CREATE TABLE METHOD (
    method_id INTEGER PRIMARY KEY,
    name VARCHAR
);
""")

con.execute("""
CREATE TABLE MENU (
    menu_id INTEGER PRIMARY KEY,
    name VARCHAR,
    method_id INTEGER
);
""")

con.execute("""
CREATE TABLE INGREDIENT (
    ingredient_id INTEGER PRIMARY KEY,
    name VARCHAR
);
""")

con.execute("""
CREATE TABLE ADDON (
    addon_id INTEGER PRIMARY KEY,
    name VARCHAR
);
""")

con.execute("""
CREATE TABLE MENU_INGREDIENT (
    menu_id INTEGER,
    ingredient_id INTEGER
);
""")

con.execute("""
CREATE TABLE MENU_ADDON (
    menu_id INTEGER,
    addon_id INTEGER
);
""")

# -------------------------------
# 4. Insert data
# -------------------------------

# METHOD
con.execute("""
INSERT INTO METHOD
SELECT row_number() OVER () AS method_id, method
FROM (SELECT DISTINCT method FROM raw_split);
""")

# MENU
con.execute("""
INSERT INTO MENU
SELECT row_number() OVER () AS menu_id, menu, NULL
FROM (SELECT DISTINCT menu FROM raw_split);
""")

# INGREDIENT
con.execute("""
INSERT INTO INGREDIENT
SELECT row_number() OVER () AS ingredient_id, ingredient
FROM (SELECT DISTINCT ingredient FROM raw_split);
""")

con.execute("""
INSERT INTO ADDON
SELECT row_number() OVER () AS addon_id, addon
FROM (SELECT DISTINCT addon FROM raw_addon_split);
""")

# -------------------------------
# 5. Relationships
# -------------------------------

# MENU -> METHOD
con.execute("""
UPDATE MENU
SET method_id = (
    SELECT method_id FROM METHOD 
    WHERE METHOD.name = (
        SELECT method FROM raw_split 
        WHERE raw_split.menu = MENU.name LIMIT 1
    )
);
""")

# MENU -> INGREDIENT
con.execute("""
INSERT INTO MENU_INGREDIENT
SELECT 
    m.menu_id,
    i.ingredient_id
FROM raw_split r
JOIN MENU m ON r.menu = m.name
JOIN INGREDIENT i ON r.ingredient = i.name;
""")

# MENU → ADDON
con.execute("""
INSERT INTO MENU_ADDON
SELECT 
    m.menu_id,
    a.addon_id
FROM raw_addon_split r
JOIN MENU m ON r.menu = m.name
JOIN ADDON a ON r.addon = a.name;
""")

# -------------------------------
# 6. TEST
# # -------------------------------
# print(con.execute("""
# SELECT m.name, i.name, method.name
# FROM MENU m
# JOIN MENU_INGREDIENT mi ON m.menu_id = mi.menu_id
# JOIN INGREDIENT i ON mi.ingredient_id = i.ingredient_id
# JOIN METHOD method ON m.method_id = method.method_id
# LIMIT 10;
# """).fetchall())

# print(con.execute("""
# SELECT m.name
# FROM MENU m
# JOIN MENU_INGREDIENT mi ON m.menu_id = mi.menu_id
# JOIN INGREDIENT i ON mi.ingredient_id = i.ingredient_id
# WHERE i.name = 'หมูสามชั้น';
# """).fetchall())

import time

start = time.time()

result = con.execute("""
SELECT DISTINCT m.name
FROM MENU m
WHERE m.menu_id NOT IN (

    -- ❌ filter INGREDIENT
    SELECT mi.menu_id
    FROM MENU_INGREDIENT mi
    JOIN INGREDIENT i ON mi.ingredient_id = i.ingredient_id
    WHERE i.name IN ('กระเทียม', 'พริก')

    UNION

    -- ❌ filter ADDON
    SELECT ma.menu_id
    FROM MENU_ADDON ma
    JOIN ADDON a ON ma.addon_id = a.addon_id
    WHERE a.name IN ('กระเทียม', 'พริก')
)
LIMIT 10;
""").fetchall()

end = time.time()

print("Result:", result)
print("SQL Time:", end - start)