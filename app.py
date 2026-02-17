# import streamlit as st
# import pandas as pd

# image_list = ['amblem.png', 'youtube.png']
# caption_list = ['Amblem', 'Youtube']
# st.header('Welcome to Turtle Code')
# st.image(image = image_list, width=100, caption = caption_list)
# st.subheader('Ohayo sekai good morning world, world , world.\
#               dr.stone')

# st.link_button('Go teen titan go', 
#                'https://youtu.be/2XPoq09uovY?si=HOByTxQI5g0AhpAZ')

import streamlit as st
import random
import time

st.set_page_config(page_title="Mystery Food", page_icon="🍳", layout="centered")

# ---------------------------
# Data (temporary mock data)
# ---------------------------
meats = ["🐷 Pork", "🐔 Chicken", "🐮 Beef", "🦐 Shrimp", "🐣 Egg"]
veggies = ["🥬 Cabbage", "🥦 Broccoli", "🥕 Carrot", "🌶️ Chili", "🧅 Onion"]
methods = ["🔥 Stir Fry", "🍲 Soup", "🍛 Curry", "🍜 Noodles", "🍢 Grill"]

# ---------------------------
# Title
# ---------------------------
st.markdown("<h1 style='text-align:center;'>Mystery Food</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;'>eat arai dee na?</p>", unsafe_allow_html=True)

st.write("")

# ---------------------------
# Slot machine containers
# ---------------------------
col1, col2, col3 = st.columns(3)

slot_meat = col1.empty()
slot_veg = col2.empty()
slot_method = col3.empty()

# initial display
slot_meat.markdown("### ❓")
slot_veg.markdown("### ❓")
slot_method.markdown("### ❓")

st.write("")

# ---------------------------
# Spin Button
# ---------------------------
if st.button("🎰 Random Menu"):
    
    # spin animation
    for _ in range(20):
        slot_meat.markdown(f"## {random.choice(meats)}")
        slot_veg.markdown(f"## {random.choice(veggies)}")
        slot_method.markdown(f"## {random.choice(methods)}")
        time.sleep(0.08)

    # final result
    final_meat = random.choice(meats)
    final_veg = random.choice(veggies)
    final_method = random.choice(methods)

    slot_meat.markdown(f"## {final_meat}")
    slot_veg.markdown(f"## {final_veg}")
    slot_method.markdown(f"## {final_method}")

    # dish name
    st.write("")
    st.success(f"✨ {final_method} {final_meat} with {final_veg} ✨")
