import streamlit as st
import spacy
import requests
import base64
import zlib

st.set_page_config(page_title="AI UML Generator", layout="wide")
st.title("AI-Based Automated UML Diagram Generator")

# Load NLP
try:
    nlp = spacy.load("en_core_web_sm")
except:
    st.error("Run: py -3.11 -m spacy download en_core_web_sm")
    st.stop()


# -------- SAMPLE BUTTON -------- #
if st.button("Load Sample SRS"):
    st.session_state.sample = """Student enrolls in Course.
Course has a Teacher.
Teacher is a Person.
Student has name.
Student has id.
Teacher manages Course."""
else:
    if "sample" not in st.session_state:
        st.session_state.sample = ""

text = st.text_area("Enter SRS Text", value=st.session_state.sample, height=200)


# -------- EXTRACTION LOGIC -------- #

def extract_classes_attributes_methods(text):
    doc = nlp(text)

    classes = {}
    relationships = []
    scores = []

    sentences = text.split(".")

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue

        words = sentence.split()
        subject = words[0].capitalize()

        if subject not in classes:
            classes[subject] = {"attributes": [], "methods": []}

        # Inheritance
        if " is a " in sentence:
            parent = words[-1].capitalize()
            relationships.append((subject, "Inheritance", parent))
            if parent not in classes:
                classes[parent] = {"attributes": [], "methods": []}
            scores.append(0.9)

        # Aggregation
        elif " has " in sentence:
            attr = words[-1].lower()
            classes[subject]["attributes"].append(attr)
            relationships.append((subject, "Aggregation", words[-1].capitalize()))
            scores.append(0.85)

        # Association (verbs)
        else:
            if len(words) > 2:
                target = words[-1].capitalize()
                relationships.append((subject, "Association", target))
                classes[subject]["methods"].append(words[1].lower() + "()")
                if target not in classes:
                    classes[target] = {"attributes": [], "methods": []}
                scores.append(0.6)

    return classes, relationships, scores


def generate_plantuml(classes, relationships):
    uml = "@startuml\n"

    for cls, content in classes.items():
        uml += f"class {cls} {{\n"
        for attr in content["attributes"]:
            uml += f"  +{attr}\n"
        for method in content["methods"]:
            uml += f"  +{method}\n"
        uml += "}\n"

    for rel in relationships:
        if rel[1] == "Inheritance":
            uml += f"{rel[0]} --|> {rel[2]}\n"
        else:
            uml += f"{rel[0]} --> {rel[2]}\n"

    uml += "@enduml"
    return uml

import zlib
import base64

def plantuml_encode(text):
    zlibbed_str = zlib.compress(text.encode('utf-8'))
    compressed_string = zlibbed_str[2:-4]

    def encode6bit(b):
        if b < 10:
            return chr(48 + b)
        b -= 10
        if b < 26:
            return chr(65 + b)
        b -= 26
        if b < 26:
            return chr(97 + b)
        b -= 26
        if b == 0:
            return '-'
        if b == 1:
            return '_'
        return '?'

    def append3bytes(b1, b2, b3):
        c1 = b1 >> 2
        c2 = ((b1 & 0x3) << 4) | (b2 >> 4)
        c3 = ((b2 & 0xF) << 2) | (b3 >> 6)
        c4 = b3 & 0x3F
        return encode6bit(c1 & 0x3F) + encode6bit(c2 & 0x3F) + encode6bit(c3 & 0x3F) + encode6bit(c4 & 0x3F)

    res = ""
    for i in range(0, len(compressed_string), 3):
        if i + 2 == len(compressed_string):
            res += append3bytes(compressed_string[i], compressed_string[i+1], 0)
        elif i + 1 == len(compressed_string):
            res += append3bytes(compressed_string[i], 0, 0)
        else:
            res += append3bytes(compressed_string[i], compressed_string[i+1], compressed_string[i+2])
    return res

# -------- UI -------- #

if st.button("Generate UML Diagram"):

    if text.strip() == "":
        st.warning("Enter SRS text first.")
    else:
        classes, relationships, scores = extract_classes_attributes_methods(text)
        uml_code = generate_plantuml(classes, relationships)

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Extracted Classes & Attributes")
            for cls, content in classes.items():
                st.write(f"**{cls}**")
                st.write("Attributes:", content["attributes"])
                st.write("Methods:", content["methods"])
                st.write("---")

        with col2:
            st.subheader("Detected Relationships")
            for rel in relationships:
                st.write(f"{rel[0]} → {rel[2]} ({rel[1]})")

        st.subheader("Generated PlantUML Code")
        st.code(uml_code)

        # -------- Render UML Diagram -------- #
        encoded = plantuml_encode(uml_code)
        plantuml_url = f"http://www.plantuml.com/plantuml/png/{encoded}"

        st.subheader("Generated UML Diagram")
        st.image(plantuml_url)

        # -------- Download Button -------- #
        st.download_button(
            label="Download .puml File",
            data=uml_code,
            file_name="generated_uml.puml",
            mime="text/plain"
        )

        # -------- Confidence Score -------- #
        if scores:
            avg_conf = sum(scores) / len(scores)
            st.subheader("Confidence Score")
            st.progress(avg_conf)
            st.write(f"{round(avg_conf*100,2)} %")