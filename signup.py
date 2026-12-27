import streamlit as st
import auth


def show_signup():

    st.markdown("""
        <style>
        .stApp {
            background: #000000;
        }

        .block-container {
            max-width: 1000px;
            padding-top: 45px;
        }

        .brand-title {
            color: #E87524;
            font-size: 40px;
            font-weight: bold;
            text-align: center;
            margin-top: 65px;
        }

        .brand-text {
            color: #000000;
            font-size: 18px;
            text-align: center;
        }

        h2, h3 {
            color: #E87524;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF;
            border-radius: 15px;
            padding: 20px;
        }

        div.stButton > button {
            background-color: #E87524;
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
                Your favourite food is just a click away!
            </p>
            <div style="text-align:center; font-size:100px;">
                🍕 🍔 🥗
            </div>
            <p class="brand-text">
                Join us and discover delicious food.
            </p>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("## Create Your Account")
        st.write("Sign up to get started!")

        with st.container(border=True):

            name = st.text_input(
                "Full Name",
                key="signup_name"
            )

            email = st.text_input(
                "Email Address",
                key="signup_email"
            )

            password = st.text_input(
                "Password",
                type="password",
                key="signup_password"
            )

            confirm = st.text_input(
                "Confirm Password",
                type="password",
                key="signup_confirm"
            )

            if st.button("Sign Up"):

                if password != confirm:
                    st.error("Passwords do not match.")

                else:
                    success, message = auth.signup(
                        name, email, password
                    )

                    if success:
                        st.success(message)
                        st.session_state.auth_page = "Login"
                        st.rerun()
                    else:
                        st.error(message)

            st.write("Already have an account?")

            if st.button("Login"):
                st.session_state.auth_page = "Login"
                st.rerun()