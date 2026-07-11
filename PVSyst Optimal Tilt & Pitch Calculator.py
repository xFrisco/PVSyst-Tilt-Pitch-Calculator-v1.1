import streamlit as st

st.set_page_config(page_title="PVsyst Batch Optimizer", page_icon="☀️")

st.title("☀️ PVsyst Optimal Tilt & Pitch Calculator")
st.write("Generate a PVsyst-compatible batch file with your desired tilt range and pitch.")

# --- 1. USER INPUTS ---
st.sidebar.header("Batch Parameters")
min_tilt = st.sidebar.number_input("Minimum Tilt (Degrees)", value=5, step=1)
max_tilt = st.sidebar.number_input("Maximum Tilt (Degrees)", value=15, step=1)
tilt_step = st.sidebar.number_input("Tilt Step (Degrees)", value=1, step=1)
pitch = st.sidebar.number_input("Row Spacing / Pitch (Meters)", value=2.82, step=0.01)

# --- 2. FILE UPLOAD ---
uploaded_file = st.file_uploader("Upload your default PVsyst Batch CSV", type="csv")

if uploaded_file is not None:
    # Read the file as raw text to avoid Pandas parsing errors
    content = uploaded_file.getvalue().decode("utf-8")
    lines = content.split("\r\n")  # PVsyst often uses Windows-style line breaks
    if len(lines) == 1:
        lines = content.split("\n")  # Fallback to standard line breaks

    metadata_lines = []
    base_comment = "Simul_Comment"  # Default fallback

    # --- 3. PARSE THE PVSYST FILE ---
    for line in lines:
        if line.startswith("SIM_"):
            # We found the first simulation line! Let's extract the comment (4th column)
            parts = line.split(",")
            if len(parts) >= 4:
                base_comment = parts[3].strip()
            break  # Stop parsing, we have what we need
        else:
            # Keep all the weird PVsyst headers and metadata exactly as they are
            metadata_lines.append(line)

    if st.button("🚀 Generate Batch File"):
        with st.spinner("Processing..."):

            new_sim_lines = []
            sim_counter = 1

            # --- 4. GENERATE NEW COMBINATIONS ---
            # Loop through the tilt range
            current_tilt = min_tilt
            while current_tilt <= max_tilt:
                # Format: Ident, tilt, pitch, Comment
                new_line = f"SIM_{sim_counter},{current_tilt:.1f},{pitch:.2f},{base_comment}"
                new_sim_lines.append(new_line)

                current_tilt += tilt_step
                sim_counter += 1

            # --- 5. RECONSTRUCT THE FILE ---
            # Add PVsyst's standard closing lines
            footer = "\n,,,\n,,,\n,,,\nDo not forget to close this file in Excel before returning to PVsyst to initiate the simulation !,,,\n"

            final_csv_content = "\n".join(metadata_lines) + "\n" + "\n".join(new_sim_lines) + footer

            st.success(f"Successfully generated {sim_counter - 1} simulation variations!")

            # --- 6. DOWNLOAD BUTTON ---
            st.download_button(
                label="📥 Download Updated Batch CSV",
                data=final_csv_content.encode("utf-8"),
                file_name="Updated_BatchParams.CSV",
                mime="text/csv"
            )

else:
    st.info("💡 Upload the base Batch CSV exported from PVsyst to get started.")