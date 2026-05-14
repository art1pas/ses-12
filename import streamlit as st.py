import streamlit as st
import pandas as pd
from fpdf import FPDF
import tempfile
import os

# Set up the Streamlit page layout
st.set_page_config(page_title="Field Discovery Report", page_icon="🌍", layout="centered")

st.title("🌍 Field Research Reporting Tool")
st.markdown("Document and report your discovery in a structured and professional way.")

# --- 1. USER INFORMATION ---
st.header("1. User Information")
researcher_name = st.text_input("Name of the Researcher")
discovery_title = st.text_input("Title of the Discovery")
discovery_notes = st.text_area("Description / Notes")

# --- 2. GPS LOCATION ---
st.header("2. GPS Location")
st.info("Enter the coordinates of the discovery.")
# Using columns for better mobile-style layout
col1, col2 = st.columns(2)
with col1:
    latitude = st.number_input("Latitude", value=0.000000, format="%.6f")
with col2:
    longitude = st.number_input("Longitude", value=0.000000, format="%.6f")

# Display the location on a map
if latitude != 0.0 and longitude != 0.0:
    map_data = pd.DataFrame({'lat': [latitude], 'lon': [longitude]})
    st.map(map_data)

# --- 3. VISUAL EVIDENCE ---
st.header("3. Visual Evidence")
camera_photo = st.camera_input("Take a photo of the discovery")

# --- 4. PDF REPORT GENERATION ---
st.header("4. Generate Report")

def generate_pdf(name, title, notes, lat, lon, photo):
    pdf = FPDF()
    pdf.add_page()
    
    # Title
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt="Scientific Field Report", ln=True, align='C')
    pdf.ln(10)
    
    # User Info
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(200, 10, txt="1. Researcher Information", ln=True)
    pdf.set_font("Arial", '', 12)
    pdf.cell(200, 10, txt=f"Name: {name}", ln=True)
    pdf.cell(200, 10, txt=f"Discovery Title: {title}", ln=True)
    pdf.multi_cell(0, 10, txt=f"Notes: {notes}")
    pdf.ln(5)
    
    # Location
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(200, 10, txt="2. GPS Location", ln=True)
    pdf.set_font("Arial", '', 12)
    pdf.cell(200, 10, txt=f"Coordinates: {lat}, {lon}", ln=True)
    pdf.ln(5)
    
    # Visual Evidence
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(200, 10, txt="3. Visual Evidence", ln=True)
    
    if photo is not None:
        # Save uploaded photo to a temporary file so FPDF can read it
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp_file:
            tmp_file.write(photo.getvalue())
            tmp_photo_path = tmp_file.name
        
        # Add image to PDF
        pdf.image(tmp_photo_path, x=10, w=100)
        
        # Clean up the temporary file
        os.remove(tmp_photo_path)
    
    # Save PDF to a temporary file to read as bytes for the download button
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_pdf:
        pdf.output(tmp_pdf.name)
        with open(tmp_pdf.name, "rb") as f:
            pdf_bytes = f.read()
            
    os.remove(tmp_pdf.name)
    return pdf_bytes

# Ensure all required fields are completed before generating the report
if st.button("Prepare PDF Report"):
    if not researcher_name or not discovery_title or not discovery_notes:
        st.error("Error: Please fill in all User Information fields (Name, Title, and Notes).")
    elif latitude == 0.0 and longitude == 0.0:
        st.error("Error: Please provide valid GPS Coordinates.")
    elif camera_photo is None:
        st.error("Error: Please capture visual evidence (photo) before generating the report.")
    else:
        st.success("All data verified! Your report is ready to download.")
        
        # Generate the PDF
        pdf_data = generate_pdf(
            researcher_name, 
            discovery_title, 
            discovery_notes, 
            latitude, 
            longitude, 
            camera_photo
        )
        
        # Provide the download button
        st.download_button(
            label="📄 Download PDF Report",
            data=pdf_data,
            file_name=f"{researcher_name.replace(' ', '_')}_Field_Report.pdf",
            mime="application/pdf"
        )