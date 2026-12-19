"""
Dashboard Page
Main application interface with all features
"""

import streamlit as st
import tempfile
import os
import hashlib
import logging
from datetime import datetime

from services.groq_service import get_groq_service
from services.executor import get_executor
from services.pdf_generator import get_pdf_generator
from services.history import get_history_manager
from utils.language_detector import detect_language, get_language_display_name, get_language_icon
from utils.session import clear_session, add_chat_message, clear_chat_history

logger = logging.getLogger(__name__)

# Initialize session state variables
if 'show_history' not in st.session_state:
    st.session_state.show_history = False

if 'current_code' not in st.session_state:
    st.session_state.current_code = ""

if 'current_language' not in st.session_state:
    st.session_state.current_language = "python"

if 'current_filename' not in st.session_state:
    st.session_state.current_filename = ""

if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

if 'analysis_result' not in st.session_state:
    st.session_state.analysis_result = {}

if 'execution_output' not in st.session_state:
    st.session_state.execution_output = {}


def show():
    """Display main dashboard"""

    # Header
    col1, col2 = st.columns([6, 1])
    with col1:
        st.markdown("# 🚀 Gen Astra AI Dashboard")

    with col2:
        if st.button("🚪 Logout"):
            clear_session()
            st.rerun()

    st.caption(f"Signed in as {st.session_state.get('user_name', 'User')} · {st.session_state.get('user_email', '')}")
    st.markdown("---")

    # History Toggle Button (always visible)
    toggle_label = "👁️ Hide History" if st.session_state.show_history else "📚 Show History"
    if st.button(toggle_label):
        st.session_state.show_history = not st.session_state.show_history
        st.rerun()

    # Layout changes based on toggle
    if st.session_state.show_history:
        sidebar_col, main_col = st.columns([1, 3])
        with sidebar_col:
            show_history_sidebar()
        with main_col:
            show_main_content()
    else:
        show_main_content()


def show_history_sidebar():
    """Display history sidebar"""

    st.markdown("### 📚 History")

    history_manager = get_history_manager()
    user_id = st.session_state.get('user_id', 'unknown')

    try:
        history = history_manager.get_user_history(user_id, limit=20)

        if not history:
            st.info("No review history yet")
        else:
            st.markdown(f"**{len(history)} Reviews**")

            for record in history:
                with st.container():
                    raw_timestamp = record.get('created_at') or record.get('timestamp')
                    try:
                        timestamp = datetime.fromisoformat(str(raw_timestamp)) if raw_timestamp else None
                    except (TypeError, ValueError):
                        timestamp = None
                    time_str = timestamp.strftime("%b %d, %I:%M %p") if timestamp else "Date unavailable"

                    lang_icon = get_language_icon(record['language'])
                    filename = record['filename'] or 'Untitled'

                    if st.button(
                        f"{lang_icon} {filename}\n{time_str}",
                        key=f"hist_{record['id']}",
                        use_container_width=True
                    ):
                        load_history_item(record)

                st.markdown("---")

            if st.button("🗑️ Clear History", use_container_width=True):
                history_manager.clear_user_history(user_id)
                st.success("History cleared!")
                st.rerun()
    except Exception as e:
        st.error(f"Error loading history: {str(e)}")


def load_history_item(record):
    """Load a history item into the current session"""

    st.session_state.current_code = record['original_code']
    # Keep the keyed Streamlit editor synchronized when restoring a saved review.
    st.session_state.code_editor = record['original_code']
    st.session_state.current_language = record['language']
    st.session_state.manual_language_input = record['language']
    st.session_state.current_filename = record['filename']

    st.session_state.analysis_result = {
        "intent": record.get("intent_analysis"),
        "errors": record.get("errors"),
        "optimized": (
            {
                "code": record["optimized_code"],
                "explanation": "Loaded from your saved review.",
            }
            if record.get("optimized_code") else None
        ),
    }

    st.session_state.optimized_code = record.get('optimized_code')
    st.session_state.execution_output = record.get('execution_output') or {}
    st.session_state.pending_execution = False

    st.rerun()


def show_main_content():
    """Display main content area"""

    # File Upload Section
    st.markdown("### 📤 Upload Code File")

    uploaded_file = st.file_uploader(
        "Choose a file",
        type=['py', 'java', 'c', 'cpp', 'cc', 'cxx', 'js'],
        help="Upload any code file - language will be auto-detected"
    )

    if uploaded_file:
        try:
            if uploaded_file.size > 65_536:
                st.error("File exceeds the 64 KB upload limit.")
            else:
                file_bytes = uploaded_file.getvalue()
                upload_fingerprint = hashlib.sha256(uploaded_file.name.encode("utf-8") + b"::" + file_bytes).hexdigest()
                if st.session_state.get("_loaded_upload_fingerprint") != upload_fingerprint:
                    code = file_bytes.decode("utf-8")
                    if len(code) > 20_000:
                        st.error("File exceeds the 20,000-character AI review limit.")
                    else:
                        language = detect_language(uploaded_file.name, code)
                        st.session_state.current_code = code
                        st.session_state.code_editor = code
                        st.session_state.current_language = language
                        st.session_state.manual_language_input = language
                        st.session_state.current_filename = uploaded_file.name
                        st.session_state._loaded_upload_fingerprint = upload_fingerprint
                        st.success(f"✅ Loaded {uploaded_file.name} ({get_language_display_name(language)})")
        except Exception as e:
            st.error(f"Error reading file: {str(e)}")

    st.markdown("---")

    # Language Selection (Manual Override)
    col_lang, col_file = st.columns([1, 3])
    with col_lang:
        st.markdown("**Language:**")
        if "manual_language_input" not in st.session_state:
            st.session_state.manual_language_input = st.session_state.current_language
        manual_lang = st.text_input(
            "Enter language",
            placeholder="e.g., python, java, c++",
            help="Auto-detected from file, or enter manually",
            key="manual_language_input"
        )
        if manual_lang and manual_lang != st.session_state.current_language:
            st.session_state.current_language = manual_lang.strip().lower()

    with col_file:
        if st.session_state.current_filename:
            st.text(f"File: {st.session_state.current_filename}")

    st.markdown("---")

    # Code Editor Section
    st.markdown("### 💻 Code Editor")

    lang_display = get_language_display_name(st.session_state.current_language)
    st.markdown(f"**Current Language:** {get_language_icon(st.session_state.current_language)} {lang_display}")

    if "code_editor" not in st.session_state:
        st.session_state.code_editor = st.session_state.current_code

    code = st.text_area(
        "Enter or edit code:",
        height=300,
        max_chars=20000,
        key="code_editor",
        help="Paste or type your code here"
    )

    st.session_state.current_code = code

    # Action Buttons
    col1, col2, col3 = st.columns(3)
    with col1:
        analyze_button = st.button("🔍 Analyze Code", use_container_width=True)
    with col2:
        execute_button = st.button("▶️ Run Code", use_container_width=True)
    with col3:
        pdf_button = st.button("📄 Generate PDF", use_container_width=True)

    st.markdown("---")

    # Analysis Section
    if analyze_button:
        if not code.strip():
            st.warning("Please enter some code first")
        elif len(code) > 20000:
            st.error("Code exceeds the 20,000-character AI review limit.")
        else:
            perform_analysis(code, st.session_state.current_language)

    if st.session_state.get('analysis_result'):
        display_analysis_results()

    # Code Execution
    if execute_button:
        if not code.strip():
            st.warning("Please enter some code first")
        else:
            st.session_state.pending_execution = True

    # Keep the input prompt alive across Streamlit reruns until the user submits it.
    if st.session_state.get("pending_execution", False):
        execute_code(code, st.session_state.current_language)

    if st.session_state.get('execution_output'):
        display_execution_results()

    # PDF Generation
    if pdf_button:
        if not code.strip():
            st.warning("Please enter some code first")
        else:
            generate_pdf_report()

    st.markdown("---")
    # AI Chatbot Section
    show_chatbot()


# ---------------- Analysis, Execution, PDF, Chatbot Functions ----------------

def perform_analysis(code: str, language: str):
    # Never leave a previous review visible as if it belonged to this submission.
    st.session_state.analysis_result = {}
    st.session_state.optimized_code = None
    groq_service = get_groq_service()
    if not groq_service.client:
        st.error(groq_service.last_error or "The AI provider is not configured. Check GROQ_API_KEY in your app secrets.")
        return

    with st.spinner("🔍 Analyzing code with AI..."):
        try:
            intent = groq_service.analyze_code_intent(code, language)
            # Stop after the first provider/format failure. Continuing to make
            # calls after a 429 or invalid key only burns more quota.
            if groq_service.last_error:
                errors = optimized = None
            else:
                errors = groq_service.detect_errors(code, language)
                if groq_service.last_error:
                    optimized = None
                else:
                    optimized = groq_service.optimize_code(code, language)
        except ValueError as exc:
            st.error(str(exc))
            return
        except Exception:
            logger.exception("Unexpected analysis pipeline failure")
            st.error("The analysis pipeline encountered an unexpected error. Check the application logs and try again.")
            return

        if intent is None and errors is None and optimized is None:
            st.error(groq_service.last_error or "The AI provider returned no usable analysis.")
            return

        st.session_state.execution_output = {}
        st.session_state.analysis_result = {
            'intent': intent,
            'errors': errors,
            'optimized': optimized
        }

        if optimized:
            st.session_state.optimized_code = optimized

        history_manager = get_history_manager()
        user_id = st.session_state.get('user_id', 'unknown')
        try:
            history_manager.add_review(
                user_id=user_id,
                filename=st.session_state.current_filename,
                language=language,
                original_code=code,
                review_summary=groq_service.generate_review_summary(intent, errors, optimized),
                intent_analysis=intent,
                errors=errors,
                optimized_code=optimized.get('code') if isinstance(optimized, dict) else None
            )
        except Exception as e:
            st.warning(f"Could not save to history: {str(e)}")

        failed_sections = [
            name for name, value in (
                ("intent analysis", intent),
                ("issue detection", errors),
                ("optimization", optimized),
            ) if value is None
        ]
        if failed_sections:
            st.warning("Partial analysis completed. Unavailable sections: " + ", ".join(failed_sections))
            if groq_service.last_error:
                st.error(groq_service.last_error)
        else:
            st.success("Analysis completed. Review the suggestions before applying changes.")
        st.rerun()


def display_analysis_results():
    result = st.session_state.analysis_result

    tab1, tab2, tab3 = st.tabs(["📋 Intent Analysis", "🔍 Error Detection", "⚡ Optimized Code"])

    with tab1:
        if result.get('intent'):
            intent = result['intent']
            st.markdown("#### Purpose")
            st.info(intent.get('purpose', 'N/A'))

            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### Expected Input")
                st.write(intent.get('input', 'N/A'))
                st.markdown("#### Time Complexity")
                st.code(intent.get('time_complexity', 'N/A'))

            with col2:
                st.markdown("#### Expected Output")
                st.write(intent.get('output', 'N/A'))
                st.markdown("#### Space Complexity")
                st.code(intent.get('space_complexity', 'N/A'))

            if 'process' in intent:
                st.markdown("#### How It Works")
                st.write(intent['process'])
        else:
            st.warning("No intent analysis available")

    with tab2:
        if result.get('errors'):
            errors = result['errors']
            total_errors = (
                len(errors.get('syntax_errors', [])) +
                len(errors.get('logical_errors', [])) +
                len(errors.get('runtime_errors', [])) +
                len(errors.get('security_issues', []))
            )
            if total_errors == 0:
                st.success("✅ No errors detected! Code looks good.")
            else:
                st.warning(f"⚠️ Found {total_errors} issue(s)")

                for err_type in ['syntax_errors', 'logical_errors', 'runtime_errors', 'security_issues']:
                    if errors.get(err_type):
                        st.markdown(f"#### {err_type.replace('_', ' ').title()}")
                        for err in errors[err_type]:
                            with st.expander(f"Line {err.get('line', '?')}: {err.get('error', 'Unknown')}"):
                                st.write(f"**Details:** {err.get('error', 'Unknown')}")
                                if 'fix' in err:
                                    st.write(f"**Fix:** {err['fix']}")

            if errors.get('summary'):
                st.markdown("#### Summary")
                st.info(errors['summary'])
        else:
            st.warning("No error analysis available")

    with tab3:
        if result.get('optimized'):
            optimized = result['optimized']
            if isinstance(optimized, dict):
                if 'explanation' in optimized:
                    st.markdown("#### Improvements Made")
                    st.info(optimized['explanation'])

                st.markdown("#### Optimized Code")
                st.code(optimized.get('code', ''), language=st.session_state.current_language)

                if st.button("📋 Use Optimized Code", use_container_width=True):
                    optimized_source = optimized.get('code', '')
                    st.session_state.current_code = optimized_source
                    st.session_state.code_editor = optimized_source
                    st.session_state.execution_output = {}
                    st.success("Optimized code loaded into editor!")
                    st.rerun()
            else:
                st.code(optimized, language=st.session_state.current_language)
        else:
            st.warning("No optimization available")


def execute_code(code: str, language: str):
    executable_langs = {"python", "java", "c", "cpp", "c++", "javascript", "js"}
    if language.lower() not in executable_langs:
        st.session_state.pending_execution = False
        st.session_state.execution_output = {
            "success": False,
            "output": "",
            "error": f"Code execution preview is not supported for {language}.",
            "returncode": -1,
            "unsupported": True,
        }
        st.rerun()
        return

    input_patterns = [
        "input(", "scanner", "cin", "readline", "readLine",
        "BufferedReader", "gets", "scanf", "Console.ReadLine",
    ]
    needs_input = any(pattern in code for pattern in input_patterns)
    user_input = ""
    if needs_input:
        st.markdown("### 📝 Program Input")
        user_input = st.text_area(
            "Enter input values (one per line):",
            height=100,
            key="user_input_exec",
        )
        if not st.button("▶️ Execute with Input", use_container_width=True):
            return

    with st.spinner(f"▶️ Executing {language} in the isolated Docker sandbox..."):
        result = get_executor().execute(code, language, user_input)
        st.session_state.execution_output = result
        st.session_state.pending_execution = False
    st.rerun()


def display_execution_results():
    st.markdown("### 📊 Execution Results")
    result = st.session_state.execution_output

    if result.get('unsupported'):
        st.info(result.get('error', 'Execution not supported'))
        return

    if result.get('success'):
        st.success("✅ Execution successful")
        if result.get('output'):
            st.markdown("#### Output:")
            st.code(result['output'], language='text')
        else:
            st.info("No output produced")
    else:
        st.error("❌ Execution failed")
        if result.get('error'):
            st.markdown("#### Error:")
            st.code(result['error'], language='text')


def generate_pdf_report():
    pdf_path = None
    with st.spinner("📄 Generating PDF report..."):
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                pdf_path = tmp.name

            analysis = st.session_state.get("analysis_result") or {}
            execution = st.session_state.get("execution_output") or None
            optimized_data = analysis.get("optimized")
            if isinstance(optimized_data, dict):
                optimized_code_str = optimized_data.get("code")
            elif isinstance(optimized_data, str):
                optimized_code_str = optimized_data
            else:
                optimized_code_str = None

            get_pdf_generator().generate_report(
                filename=pdf_path,
                code=st.session_state.get("current_code", ""),
                language=st.session_state.get("current_language", "unknown"),
                intent_analysis=analysis.get("intent"),
                error_analysis=analysis.get("errors"),
                optimized_code=optimized_code_str,
                execution_result=execution,
            )

            with open(pdf_path, "rb") as report_file:
                pdf_data = report_file.read()
            if not pdf_data.startswith(b"%PDF"):
                raise RuntimeError("The generated file is not a valid PDF document.")

            st.download_button(
                label="📥 Download PDF Report",
                data=pdf_data,
                file_name=f"gen_astra_code_review_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
            st.success("PDF report is ready to download.")
        except Exception as exc:
            logger.exception("PDF report generation failed")
            st.error(f"Could not generate the PDF report ({type(exc).__name__}). Please retry. If it continues, check the app logs.")
        finally:
            if pdf_path:
                try:
                    os.unlink(pdf_path)
                except OSError:
                    logger.warning("Could not remove temporary PDF file: %s", pdf_path)


def show_chatbot():
    st.markdown("### 🤖 AI Code Assistant")
    for msg in st.session_state.chat_history:
        role = "**You:**" if msg['role'] == 'user' else "**AI:**"
        st.markdown(f"{role} {msg['content']}")
        st.markdown("---")

    col1, col2 = st.columns([5, 1])
    with col1:
        user_query = st.text_input("Ask about your code:", max_chars=4000, key="chat_input")
    with col2:
        send = st.button("Send", use_container_width=True)

    if send and user_query:
        if not st.session_state.current_code.strip():
            st.warning("Please load some code first")
        else:
            groq_service = get_groq_service()
            if not groq_service.client:
                st.error(groq_service.last_error or "AI service is not configured.")
            else:
                with st.spinner("🤖 Thinking..."):
                    previous_messages = list(st.session_state.chat_history)
                    response = groq_service.chat_about_code(
                        st.session_state.current_code,
                        st.session_state.current_language,
                        user_query,
                        previous_messages
                    )
                    add_chat_message("user", user_query)
                    if response:
                        add_chat_message("assistant", response)
                        st.rerun()
                    else:
                        # Keep the error visible; rerunning immediately would erase it.
                        st.error(groq_service.last_error or "Failed to get a response from the AI provider.")

    if st.session_state.chat_history:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            clear_chat_history()
            st.rerun()
