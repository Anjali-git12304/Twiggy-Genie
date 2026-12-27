import streamlit as st
import auth


def show_login():

    st.markdown("""
        <style>
        .stApp {
            background: #000000;
        }

        .block-container {
            max-width: 1000px;
            padding-top: 60px;
        }

        h1, h2, h3 {
            color: #E87524;
        }

        .brand-title {
            color: #E87524;
            font-size: 42px;
            font-weight: bold;
            text-align: center;
            margin-top: 80px;
        }

        .brand-text {
            color: #654321;
            font-size: 19px;
            text-align: center;
        }

        div.stButton > button {
            background-color: #F47B20;
            color: white;
            border-radius: 10px;
            border: none;
            height: 45px;
            font-weight: bold;
            width: 100%;
        }

        div.stButton > button:hover {
            background-color: #D96516;
            color: white;
        }
        </style>
    """, unsafe_allow_html=True)

    left, right = st.columns(2, gap="large")

    with left:
        st.markdown("""
            <div class="brand-title">🍽️ Twiggy Genie</div>
            <p class="brand-text">
                Delicious food, delivered with love!
            </p>
            <div style="text-align:center; font-size:100px;">
                🍕 🍔 🥗
            </div>
            <p class="brand-text">
                Discover your favourite restaurants
                and order delicious meals.
            </p>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("## Welcome Back! 👋")
        st.write("Login to continue to Twiggy Genie")

        with st.container(border=True):

            email = st.text_input(
                "Email Address",
                key="user_login_email"
            )

            password = st.text_input(
                "Password",
                type="password",
                key="user_login_password"
            )

            if st.button("Login"):

                success, username = auth.login(email, password)

                if success:
                    st.session_state.logged_in = True
                    st.session_state.user_name = username
                    st.success(f"Welcome {username}!")
                    st.rerun()

                else:
                    st.error("Invalid email or password.")

            st.write("Don't have an account?")

            if st.button("Create New User / Sign Up"):
                st.session_state.auth_page = "Signup"
                st.rerun()