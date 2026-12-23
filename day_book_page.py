
import streamlit as st
import pandas as pd
import io
from supabase import create_client


BUCKET_NAME = "day-book"
FILE_NAME = "DayBook Sale Report Dec-26.xlsx"


def render_day_book_page():

    st.title("📒 Day Book")
    st.caption("View and download the latest Day Book Excel file.")
    st.divider()

    try:
        supabase_url = st.secrets["SUPABASE_URL"]
        service_role_key = st.secrets["SUPABASE_SERVICE_ROLE_KEY"]

        # Server-side client. Service role key must remain private.
        storage_client = create_client(
            supabase_url,
            service_role_key
        )

        file_bytes = (
            storage_client
            .storage
            .from_(BUCKET_NAME)
            .download(FILE_NAME)
        )

        if not file_bytes:
            st.warning("Day Book file is empty.")
            return

        st.success("Day Book file loaded successfully.")

        # Excel workbook preview
        excel_file = pd.ExcelFile(
            io.BytesIO(file_bytes)
        )

        sheet_names = excel_file.sheet_names

        if sheet_names:
            selected_sheet = st.selectbox(
                "Select Sheet",
                sheet_names
            )

            df = pd.read_excel(
                io.BytesIO(file_bytes),
                sheet_name=selected_sheet
            )

            st.subheader(f"Preview: {selected_sheet}")
            st.dataframe(
                df,
                use_container_width=True,
                height=500
            )

        st.divider()

        st.download_button(
            label="⬇️ Download Day Book",
            data=file_bytes,
            file_name=FILE_NAME,
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
            use_container_width=True
        )

    except KeyError:
        st.error(
            "SUPABASE_SERVICE_ROLE_KEY is missing from "
            "Streamlit secrets."
        )

    except Exception as e:
        error_text = str(e).lower()

        if "not found" in error_text or "404" in error_text:
            st.warning(
                "Day Book file abhi Storage mein available nahi hai."
            )
        else:
            st.error(
                f"Day Book load nahi ho paya: {e}"
            )
