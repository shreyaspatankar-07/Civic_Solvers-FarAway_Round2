# pages/Local_Post.py
"""
Local Post — integrated into Civic Solvers deployment.
Accessible at: civicsolvers.streamlit.app/Local_Post
"""
import sys
import os

# Add local_post folder to Python path so its imports resolve
_LOCAL_POST_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "local_post"
)
if _LOCAL_POST_DIR not in sys.path:
    sys.path.insert(0, _LOCAL_POST_DIR)

import streamlit as st

st.set_page_config(
    page_title="Local Post | Civic Solvers",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Sidebar branding ──────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/news.png", width=56)
    st.markdown("## 📰 Local Post")
    st.caption("Community news, ward updates & civic bulletins")
    st.divider()
    st.markdown("### 🧭 Navigation")
    try:
        st.page_link("app.py", label="← Return to Civic Solvers Hub", icon="🏛️")
    except Exception:
        st.markdown("[← Return to Civic Solvers Hub](/)")

# ── Load and run the Local Post app ──────────────────────────
try:
    # Import and execute Local Post main module
    import app as _lp_main

    # If Local Post has a run() or main() function, call it:
    if hasattr(_lp_main, "run"):
        _lp_main.run()
    elif hasattr(_lp_main, "main"):
        _lp_main.main()
    else:
        # If Local Post is a script (no function), exec it directly
        _lp_script = os.path.join(_LOCAL_POST_DIR, "app.py")
        if os.path.exists(_lp_script):
            with open(_lp_script, "r", encoding="utf-8") as _f:
                exec(compile(_f.read(), _lp_script, "exec"),
                     {"__file__": _lp_script, "__name__": "__main__"})
        else:
            st.error(
                "Local Post entry point not found. "
                "Check that local_post/app.py exists."
            )

except ImportError as _ie:
    st.error(f"Could not load Local Post module: {_ie}")
    st.info(
        "Make sure all Local Post dependencies are in requirements.txt "
        "and the source files are in the local_post/ folder."
    )
except Exception as _e:
    st.error(f"Local Post encountered an error: {_e}")
    import traceback
    st.code(traceback.format_exc())
