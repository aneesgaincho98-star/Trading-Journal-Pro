import streamlit as st


def login():

    if "logged_in" not in st.session_state:
        st.session_state.logged_in=False

    return st.session_state.logged_in


def logout():

    if st.sidebar.button("🚪 Logout"):

        st.session_state.clear()
        st.rerun()