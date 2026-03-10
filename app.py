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

# Test Neo4j connection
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
def get_random_food():
    query = """
    MATCH (m:MENU)
    WITH m ORDER BY rand() LIMIT 1

    OPTIONAL MATCH (i:INGREDIENT)-[:USED_IN]->(m)
    OPTIONAL MATCH (v:VEGETABLE)-[:PART_OF]->(m)
    OPTIONAL MATCH (c:CARB)-[:BASE_OF]->(m)
    OPTIONAL MATCH (method:METHOD)<-[:COOKED_BY]-(m)

    RETURN 
    m.name AS menu,
    collect(DISTINCT i.name)[0] AS ingredient,
    collect(DISTINCT v.name)[0] AS vegetable,
    collect(DISTINCT c.name)[0] AS carb,
    collect(DISTINCT method.name)[0] AS method
    """

    with driver.session() as session:
        result = session.run(query)
        record = result.single()

        if record:
            return (
                record["menu"],
                record["ingredient"] or "?",
                record["vegetable"] or "?",
                record["carb"] or "?",
                record["method"] or "?"
            )
        else:
            return ("No Menu", "?", "?", "?", "?")
        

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
col1, col2, col3, col4 = st.columns([1.2, 1.2, 1.2, 1.2])

slot_meat = col1.empty()
slot_veg = col2.empty()
slot_carb = col3.empty()
slot_method = col4.empty()

slot_meat.markdown("### ❓")
slot_veg.markdown("### ❓")
slot_carb.markdown("### ❓")
slot_method.markdown("### ❓")

st.write("")


# -----------------------------------
# Random Button
# -----------------------------------
if st.button("🎰 Random Menu"):

    # 🎰 Fake spin animation

    style = "text-align:center; font-size:22px; font-weight:bold;"

    for _ in range(25):

        random_meat = random.choice(ingredients)
        random_veg = random.choice(vegetables)
        random_carb = random.choice(carbs)
        random_method = random.choice(methods)

        slot_meat.markdown(
            f"<div style='{style}'>{get_emoji('INGREDIENT', random_meat)} {random_meat}</div>", unsafe_allow_html=True)

        slot_veg.markdown(
            f"<div style='{style}'>{get_emoji('VEGETABLE', random_veg)} {random_veg}</div>", unsafe_allow_html=True)

        slot_carb.markdown(
            f"<div style='{style}'>{get_emoji('CARB', random_carb)} {random_carb}</div>", unsafe_allow_html=True)

        slot_method.markdown(
            f"<div style='{style}'>{get_emoji('METHOD', random_method)} {random_method}</div>", unsafe_allow_html=True)

        time.sleep(0.05)


    # 🔥 Real data from Neo4j
    menu, meat, veg, carb, method = get_random_food()

    emoji_meat = get_emoji("INGREDIENT", meat)
    emoji_veg = get_emoji("VEGETABLE", veg)
    emoji_carb = get_emoji("CARB", carb)
    emoji_method = get_emoji("METHOD", method)

    # style = "text-align:center; font-size:22px; font-weight:bold;"

    slot_meat.markdown(f"<div style='{style}'>{emoji_meat} {meat}</div>", unsafe_allow_html=True)
    slot_veg.markdown(f"<div style='{style}'>{emoji_veg} {veg}</div>", unsafe_allow_html=True)
    slot_carb.markdown(f"<div style='{style}'>{emoji_carb} {carb}</div>", unsafe_allow_html=True)
    slot_method.markdown(f"<div style='{style}'>{emoji_method} {method}</div>", unsafe_allow_html=True)

    st.success(f"✨ {menu} ✨")
