import streamlit as st
import time
from neo4j import GraphDatabase
from ui_config import EMOJI_MAP
import random

# -----------------------------------
# Page Config
# -----------------------------------
st.set_page_config(page_title="Mystery Food", page_icon="🍳", layout="centered")

# -----------------------------------
# Neo4j Connection
# -----------------------------------
URI = "neo4j://localhost:7687"
USERNAME = "neo4j"
PASSWORD = "hedorigin"   # 🔥 change this

@st.cache_resource
def init_driver():
    return GraphDatabase.driver(URI, auth=(USERNAME, PASSWORD))

driver = init_driver()

# -----------------------------------
# Test Neo4j connection
# -----------------------------------
try:
    with driver.session() as session:
        session.run("RETURN 1")
    st.success("✅ Connected to Neo4j")
except Exception as e:
    st.error(f"❌ Neo4j connection failed: {e}")


# -----------------------------------
# Emoji
# -----------------------------------
def get_emoji(label, name):
    return EMOJI_MAP.get(label, {}).get(name, "❓")

# -----------------------------------
# Query Function
# -----------------------------------
def get_random_food(avoid_list=[]):
    query = """
    MATCH (m:MENU)-[:COOKED_BY]->(method:METHOD)

    WHERE NOT EXISTS {
        MATCH (m)<-[:ADDED_TO]-(a:ADDON)
        WHERE a.name IN $avoid_list
    }

    WITH m, method ORDER BY rand() LIMIT 1

    OPTIONAL MATCH (i:INGREDIENT)-[:USED_IN]->(m)

    RETURN 
    m.name AS menu,
    collect(DISTINCT i.name) AS ingredients,
    method.name AS method
    """

    with driver.session() as session:
        for _ in range(5):  # retry
            result = session.run(query, avoid_list=avoid_list)
            record = result.single()

            if record:
                return (
                    record["menu"],
                    record["ingredients"] or [],
                    record["method"]
                )

        return ("No Menu Found 😢", [], "?")

# -----------------------------------
# Get nodes
# -----------------------------------
def get_nodes(label):
    query = f"MATCH (n:{label}) RETURN n.name AS name"
    
    with driver.session() as session:
        result = session.run(query)
        return [r["name"] for r in result]

ingredients = get_nodes("INGREDIENT")
vegetables = get_nodes("VEGETABLE")
carbs = get_nodes("CARB")
methods = get_nodes("METHOD")


# -----------------------------------
# Title
# -----------------------------------
st.markdown("<h1 style='text-align:center;'>Mystery Food</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;'>eat arai dee na?</p>", unsafe_allow_html=True)
st.write("")


# -----------------------------------
# Slot Machine Layout
# -----------------------------------
col1, col2, col3 = st.columns(3)

slop_ing1 = col1.empty()
slop_ing2 = col2.empty()
slop_method = col3.empty()

slop_ing1.markdown("### ❓")
slop_ing2.markdown("### ❓")
slop_method.markdown("### ❓")

st.write("")

# -----------------------------------
# Add "Mai-Ao" UI
# -----------------------------------

# get addon list from Neo4j
def get_addons():
    query = "MATCH (a:ADDON) RETURN a.name AS name"
    with driver.session() as session:
        return [r["name"] for r in session.run(query)]

addons = get_addons()

# -----------------------------------
# user select unwanted
# -----------------------------------

st.markdown("""
<style>
/* Reduce space under your custom label */
.custom-label {
    margin-bottom: -10px;
}

/* Reduce space above multiselect */
div[data-testid="stMultiSelect"] {
    margin-top: -10px;
}
</style>
""", unsafe_allow_html=True)


st.markdown("""
<p class='custom-label' style='font-size:22px; font-weight:600; color:#FF4B4B;'>
🙅‍♀️ Mai-Ao (I don't want...)⬇
</p>
""", unsafe_allow_html=True)

avoid_list = st.multiselect("", addons)

# avoid_list = st.multiselect("🙅‍♀️ Mai-Ao (I don't want...)⬇️", addons)

# -----------------------------------
# Random Button
# -----------------------------------
if st.button("🎰 Random Menu"):

    # 🎰 Fake spin animation

    style = "text-align:center; font-size:22px; font-weight:bold;"

    for _ in range(25):

        random_ing1 = random.choice(ingredients) if ingredients else "?"
        random_ing2 = random.choice(ingredients) if ingredients else "?"
        random_method = random.choice(methods) if methods else "?"

        slop_ing1.markdown(
            f"<div style='{style}'>{get_emoji('INGREDIENT', random_ing1)} {random_ing1}</div>",
            unsafe_allow_html=True)

        slop_ing2.markdown(
            f"<div style='{style}'>{get_emoji('INGREDIENT', random_ing2)} {random_ing2}</div>",
            unsafe_allow_html=True)

        slop_method.markdown(
            f"<div style='{style}'>{get_emoji('METHOD', random_method)} {random_method}</div>",
            unsafe_allow_html=True)

        time.sleep(0.05)


    # 🔥 Real data from Neo4j
    menu, ingredients, method = get_random_food(avoid_list)

    # pick 2 ingredients from SAME menu
    if len(ingredients) >= 2:
        ing1, ing2 = random.sample(ingredients, 2)
    elif len(ingredients) == 1:
        ing1 = ing2 = ingredients[0]
    else:
        ing1 = ing2 = "?"

    emoji_ing1 = get_emoji("INGREDIENT", ing1)
    emoji_ing2 = get_emoji("INGREDIENT", ing2)
    emoji_method = get_emoji("METHOD", method)

    # style = "text-align:center; font-size:22px; font-weight:bold;"

    if menu == "No Menu Found 😢":
        st.error("No menu matches your preferences 😭 Try removing some filters")
    else:
        st.markdown(
            f"<h2 style='text-align:center;color:green;'>✨ {menu} ✨</h2>",
            unsafe_allow_html=True
        )

    slop_ing1.markdown(f"<div style='{style}'>{emoji_ing1} {ing1}</div>", unsafe_allow_html=True)
    slop_ing2.markdown(f"<div style='{style}'>{emoji_ing2} {ing2}</div>", unsafe_allow_html=True)
    slop_method.markdown(f"<div style='{style}'>{emoji_method} {method}</div>", unsafe_allow_html=True)


# -----------------------------------
# Test
# -----------------------------------

# import time

# start = time.time()
# with driver.session() as session:
#     result = session.run("""
#     MATCH (m:MENU)
#     WHERE NOT EXISTS {
#         MATCH (m)<-[:USED_IN]-(i:INGREDIENT)
#         WHERE i.name IN ['กระเทียม', 'พริก']}
#     AND NOT EXISTS {
#         MATCH (m)<-[:ADDED_TO]-(a:ADDON)
#         WHERE a.name IN ['กระเทียม', 'พริก']}
#     RETURN DISTINCT m.name
#     LIMIT 10
#     """).data()
# end = time.time()

# print("Neo4j Result:", result)
# print("Neo4j Time:", end - start)

