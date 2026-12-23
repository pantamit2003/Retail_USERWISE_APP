import io

import pandas as pd
import streamlit as st


# The Excel file must be uploaded manually in Supabase Storage using
# this exact bucket and object name. Replace the existing object to update it.
DAY_BOOK_BUCKET = "day-book"
DAY_BOOK_OBJECT = "Day_Book.xlsx"


def render_day_book_page(supabase):
    """Display the shared Day Book Excel preview and download action."""

    st.title("📒 Day Book")
    st.caption("Latest Day Book shared by the administrator.")
    st.divider()

    try:
        with st.spinner("Loading Day Book..."):
            file_bytes = supabase.storage.from_(DAY_BOOK_BUCKET).download(
                DAY_BOOK_OBJECT
            )
    except Exception:
        st.warning("Day Book file abhi available nahi hai.")
        st.info(
            "Admin se confirm karein ki Supabase Storage ke "
            "'day-book' bucket mein 'Day_Book.xlsx' upload hai "
            "aur app ke Supabase key ko file read karne ki permission hai."
        )
        return

    if not file_bytes:
        st.warning("Day Book file empty hai. Admin se file dobara upload karne ko kahein.")
        return

    st.success("Day Book available hai.")
    st.write(f"**File:** {DAY_BOOK_OBJECT}")

    st.download_button(
        label="⬇️ Download Day Book Excel",
        data=file_bytes,
        file_name=DAY_BOOK_OBJECT,
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )

    st.subheader("📄 Excel Preview")
    try:
        preview_df = pd.read_excel(io.BytesIO(file_bytes), sheet_name=0)
        if preview_df.empty:
            st.info("Excel ki first sheet mein koi row nahi hai.")
        else:
            st.caption(
                f"First sheet preview · {len(preview_df):,} rows · "
                f"{len(preview_df.columns):,} columns"
            )
            st.dataframe(
                preview_df,
                use_container_width=True,
                hide_index=True,
            )
    except Exception as exc:
        st.error(f"Excel preview load nahi ho paaya: {exc}")
        st.caption("Aap phir bhi upar diye gaye button se original Excel download kar sakte hain.")
