# AI-Based Automated UML Diagram Generator

## Overview
This project automatically converts SRS (Software Requirement Specification) text into UML Class Diagrams using NLP and rule-based extraction.

## Features
- Extracts Classes, Attributes, and Methods
- Detects Relationships (Association, Aggregation, Inheritance)
- Generates PlantUML Code
- Renders UML Diagram
- Provides Confidence Score

## Technologies Used
- Python 3.11
- Streamlit
- SpaCy
- PlantUML

## How to Run
1. Install dependencies:
   pip install -r requirements.txt

2. Run the application:
   py -3.11 -m streamlit run app.py
