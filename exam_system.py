""" Enhanced Exam System with Mobile UI, RAG, and ML Analytics - Complete Version """

import streamlit as st
import random
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import logging
import json
import time
from database import db
from utils import (
    calculate_score, format_time, render_export_options, render_mobile_metric, 
    format_datetime, get_grade_text
)

class ExamSystem:
    """Enhanced exam system with mobile support, RAG, and ML analytics"""

    def __init__(self, ai_generator):
        self.ai = ai_generator

        # Lazy load ML and RAG systems to avoid circular imports
        self._ml = None
        self._rag = None

    @property
    def ml(self):
        """Lazy load ML analytics"""
        if self._ml is None:
            try:
                from ml_analytics import get_ml_analytics
                self._ml = get_ml_analytics()
            except ImportError:
                self._ml = None
        return self._ml

    @property
    def rag(self):
        """Lazy load RAG system"""
        if self._rag is None:
            try:
                from rag_system import get_rag_system
                self._rag = get_rag_system()
            except ImportError:
                self._rag = None
        return self._rag

    def render_dashboard(self, user: Dict[str, Any]):
        """Enhanced mobile-responsive dashboard"""
        st.title("🏠 Dashboard")

        # Check if mobile
        is_mobile = self._is_mobile_device()

        # User stats with caching
        stats = self._get_cached_user_stats(user["username"])

        # Mobile/Desktop layout
        if is_mobile:
            self._render_mobile_dashboard(stats, user)
        else:
            self._render_desktop_dashboard(stats, user)

        # ML powered insights
        if self.ml:
            self._render_ml_insights(user["username"], is_mobile)

        # Quick actions
        self._render_quick_actions(is_mobile)

        # Performance chart
        if stats.get("recent_scores") and len(stats["recent_scores"]) > 1:
            self._render_performance_chart(stats["recent_scores"], is_mobile)

        # Recent activity
        self._render_recent_activity(user["username"], is_mobile)

    def _is_mobile_device(self) -> bool:
        """Detect mobile device"""
        return st.session_state.get("mobile_mode", False)

    @st.cache_data(ttl=300)
    def _get_cached_user_stats(_self, username: str) -> Dict[str, Any]:
        """Get cached user statistics"""
        return db.get_analytics(username)

    def _render_mobile_dashboard(self, stats: Dict, user: Dict):
        """Mobile-optimized dashboard"""
        # Metrics in 2x2 grid
        col1, col2 = st.columns(2)

        with col1:
            render_mobile_metric("📝 Bài đã làm", str(stats["total_attempts"]))
            render_mobile_metric("🏆 Cao nhất", f"{stats['best_score']:.1f}%")

        with col2:
            render_mobile_metric("📊 Điểm TB", f"{stats['avg_score']:.1f}%")
            render_mobile_metric("✅ Tỷ lệ đậu", f"{stats['pass_rate']:.1f}%")

    def _render_desktop_dashboard(self, stats: Dict, user: Dict):
        """Desktop dashboard"""
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("🎯 Bài đã làm", stats["total_attempts"])
        with col2:
            st.metric("📊 Điểm TB", f"{stats['avg_score']:.1f}%")
        with col3:
            st.metric("🏆 Cao nhất", f"{stats['best_score']:.1f}%")
        with col4:
            st.metric("✅ Tỷ lệ đậu", f"{stats['pass_rate']:.1f}%")

    def _render_ml_insights(self, username: str, is_mobile: bool):
        """Render ML-powered insights"""
        with st.expander("🤖 AI Insights", expanded=not is_mobile):
            try:
                # Score prediction
                prediction = self.ml.predict_user_score(username)
                if prediction["prediction"]:
                    if is_mobile:
                        st.info(f"🎯 **Dự đoán điểm:** {prediction['prediction']}%")
                        st.caption(f"Độ tin cậy: {prediction['confidence']} | Xu hướng: {prediction['trend']}")
                    else:
                        col1, col2 = st.columns(2)
                        with col1:
                            st.info(f"🎯 **Dự đoán điểm:** {prediction['prediction']}%")
                            st.caption(f"Độ tin cậy: {prediction['confidence']}")
                        with col2:
                            trend_emoji = {"improving": "📈", "declining": "📉", "stable": "➡️"}
                            st.info(f"{trend_emoji.get(prediction['trend'], '➡️')} **Xu hướng:** {prediction['trend']}")

                # Recommendations
                recommendations = self.ml.get_personalized_recommendations(username)
                if recommendations:
                    st.write("💡 **Gợi ý học tập:**")
                    for rec in recommendations[:2]:  # Show top 2
                        priority_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}
                        st.write(f"{priority_emoji.get(rec['priority'], '🔵')} {rec['message']}")

            except Exception as e:
                st.info("🤖 AI insights đang tải...")
                logging.error(f"ML insights error: {e}")

    def _render_quick_actions(self, is_mobile: bool):
        """Render quick action buttons"""
        st.subheader("🚀 Thao Tác Nhanh")

        if is_mobile:
            # Mobile: Vertical layout
            if st.button("📝 Tạo đề thi", key="mobile_create", type="primary", use_container_width=True):
                st.session_state.current_page = "📝 Tạo Đề"
                st.rerun()
            if st.button("📚 Làm bài thi", key="mobile_take", use_container_width=True):
                st.session_state.current_page = "📚 Bài Thi"
                st.rerun()
            if st.button("📊 Xem kết quả", key="mobile_results", use_container_width=True):
                st.session_state.current_page = "📊 Kết Quả"
                st.rerun()
        else:
            # Desktop: Horizontal layout
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("📝 Tạo đề thi", key="desktop_create", type="primary", use_container_width=True):
                    st.session_state.current_page = "📝 Tạo Đề"
                    st.rerun()
            with col2:
                if st.button("📚 Làm bài thi", key="desktop_take", use_container_width=True):
                    st.session_state.current_page = "📚 Bài Thi"
                    st.rerun()
            with col3:
                if st.button("📊 Xem kết quả", key="desktop_results", use_container_width=True):
                    st.session_state.current_page = "📊 Kết Quả"
                    st.rerun()

    def _render_performance_chart(self, scores: List[float], is_mobile: bool):
        """Enhanced performance chart"""
        st.subheader("📈 Xu Hướng Điểm Số")

        # Create chart data
        chart_data = {
            "Lần thi": list(range(1, len(scores) + 1)),
            "Điểm": scores
        }

        # Add trend line for more than 5 scores
        if len(scores) > 5:
            import numpy as np
            x = np.array(range(len(scores)))
            z = np.polyfit(x, scores, 1)
            trend = np.poly1d(z)(x)
            chart_data["Xu hướng"] = trend.tolist()

        st.line_chart(chart_data, x="Lần thi")

        # Show trend analysis
        if len(scores) >= 3:
            recent_avg = sum(scores[-3:]) / 3
            earlier_avg = sum(scores[:-3]) / len(scores[:-3]) if len(scores) > 3 else recent_avg

            if recent_avg > earlier_avg + 5:
                st.success("📈 Bạn đang tiến bộ tốt!")
            elif recent_avg < earlier_avg - 5:
                st.warning("📉 Cần ôn tập thêm để cải thiện")
            else:
                st.info("➡️ Kết quả ổn định")

    def _render_recent_activity(self, username: str, is_mobile: bool):
        """Render recent activity"""
        st.subheader("📋 Hoạt Động Gần Đây")

        recent_results = db.get_user_results(username)[-5:]  # Last 5 results

        if not recent_results:
            st.info("📭 Chưa có hoạt động nào")
            return

        for result in reversed(recent_results):  # Show newest first
            exam = db.get_exam(result["exam_id"])
            exam_title = exam["title"] if exam else "Đề thi đã xóa"

            if is_mobile:
                # Mobile: Vertical layout
                score_color = "🟢" if result["score"] >= 60 else "🔴"
                created_at = datetime.fromisoformat(result["created_at"])

                st.markdown(f"""
                **📚 {exam_title}**
                {score_color} {result['score']:.1f}% • 📅 {created_at.strftime("%d/%m %H:%M")}
                """)
                st.markdown("---")
            else:
                # Desktop: Horizontal layout
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.write(f"📚 {exam_title}")
                with col2:
                    score_color = "🟢" if result["score"] >= 60 else "🔴"
                    st.write(f"{score_color} {result['score']:.1f}%")
                with col3:
                    created_at = datetime.fromisoformat(result["created_at"])
                    st.write(created_at.strftime("%d/%m %H:%M"))

    def render_exams(self, user: Dict[str, Any]):
        """Mobile-responsive exam list"""
        st.title("📚 Danh Sách Bài Thi")

        exams = db.get_exams()
        is_mobile = self._is_mobile_device()

        if not exams:
            st.info("📭 Chưa có bài thi nào. Hãy tạo bài thi đầu tiên!")
            if st.button("➕ Tạo đề thi đầu tiên", key="create_first_exam", use_container_width=True):
                st.session_state.current_page = "📝 Tạo Đề"
                st.rerun()
            return

        # Mobile-optimized filters
        if is_mobile:
            search_term = st.text_input("🔍 Tìm kiếm:", placeholder="Nhập tên đề thi...")
            sort_by = st.selectbox("📊 Sắp xếp:", ["Mới nhất", "Cũ nhất", "Nhiều lượt thi nhất"])
        else:
            col1, col2 = st.columns(2)
            with col1:
                search_term = st.text_input("🔍 Tìm kiếm:", placeholder="Nhập tên đề thi...")
            with col2:
                sort_by = st.selectbox("📊 Sắp xếp:", ["Mới nhất", "Cũ nhất", "Nhiều lượt thi nhất"])

        # Filter and display exams
        filtered_exams = self._filter_exams(exams, search_term, sort_by)

        for exam in filtered_exams:
            self._render_exam_card(exam, user, is_mobile)

    def _filter_exams(self, exams: List[Dict], search_term: str, sort_by: str) -> List[Dict]:
        """Filter and sort exams"""
        # Filter by search term
        if search_term:
            filtered = [exam for exam in exams if search_term.lower() in exam["title"].lower()]
        else:
            filtered = exams.copy()

        # Sort exams
        if sort_by == "Mới nhất":
            filtered.sort(key=lambda x: x["created_at"], reverse=True)
        elif sort_by == "Cũ nhất":
            filtered.sort(key=lambda x: x["created_at"])
        elif sort_by == "Nhiều lượt thi nhất":
            # Get attempt counts for sorting
            exam_attempts = {}
            for exam in filtered:
                results = [r for r in db.get_user_results("") if r.get("exam_id") == exam["id"]]
                exam_attempts[exam["id"]] = len(results)
            filtered.sort(key=lambda x: exam_attempts.get(x["id"], 0), reverse=True)

        return filtered

    def _render_exam_card(self, exam: Dict[str, Any], user: Dict[str, Any], is_mobile: bool):
        """Mobile-responsive exam card"""
        with st.container():
            # Get exam statistics
            exam_results = [r for r in db.get_user_results("") if r.get("exam_id") == exam["id"]]

            if is_mobile:
                # Mobile: vertical layout
                st.markdown(f"### 📖 {exam['title']}")
                st.caption(f"🔢 {len(exam['questions'])} câu • 👤 {exam.get('created_by', 'Unknown')}")

                # Source indicator
                if exam.get("source"):
                    source_emoji = {"AI": "🤖", "RAG": "📚", "Manual": "✍️"}
                    st.caption(f"{source_emoji.get(exam['source'], '📄')} {exam['source']}")

                if exam.get("description"):
                    st.write(exam["description"])

                # Statistics
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("👥 Lượt thi", len(exam_results))
                with col2:
                    if exam_results:
                        avg_score = sum(r["score"] for r in exam_results) / len(exam_results)
                        st.metric("📊 Điểm TB", f"{avg_score:.1f}%")

                # Action buttons
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("🚀 Làm bài", key=f"mobile_take_{exam['id']}", type="primary", use_container_width=True):
                        self._start_exam(exam["id"], user)
                with col2:
                    if st.button("👁️ Chi tiết", key=f"mobile_view_{exam['id']}", use_container_width=True):
                        self._show_exam_details(exam)
            else:
                # Desktop: horizontal layout
                col1, col2, col3 = st.columns([3, 1, 1])

                with col1:
                    # Source indicator
                    source_icon = ""
                    if exam.get("source"):
                        source_emoji = {"AI": "🤖", "RAG": "📚", "Manual": "✍️"}
                        source_icon = source_emoji.get(exam["source"], "📄")

                    st.markdown(f"### {source_icon} 📖 {exam['title']}")
                    st.caption(f"🔢 {len(exam['questions'])} câu • 👤 {exam.get('created_by', 'Unknown')}")

                    if exam.get("description"):
                        st.write(exam["description"])

                with col2:
                    st.metric("👥 Lượt thi", len(exam_results))
                    if exam_results:
                        avg_score = sum(r["score"] for r in exam_results) / len(exam_results)
                        st.metric("📊 Điểm TB", f"{avg_score:.1f}%")

                with col3:
                    if st.button("🚀 Làm bài", key=f"desktop_take_{exam['id']}", type="primary"):
                        self._start_exam(exam["id"], user)
                    if st.button("👁️ Chi tiết", key=f"desktop_view_{exam['id']}"):
                        self._show_exam_details(exam)

            st.markdown("---")

    def _start_exam(self, exam_id: int, user: Dict[str, Any]):
        """Start exam with mobile detection"""
        exam = db.get_exam(exam_id)
        if not exam:
            st.error("❌ Không tìm thấy bài thi")
            return

        # Initialize exam session
        st.session_state.update({
            "exam_taking": True,
            "current_exam_id": exam_id,
            "exam_questions": exam["questions"].copy(),
            "user_answers": {},
            "current_question": 0,
            "exam_start_time": datetime.now().isoformat(),
            "exam_title": exam["title"],
            "exam_layout": "single" if self._is_mobile_device() else "scroll",
            "mobile_mode": self._is_mobile_device()
        })

        # Shuffle questions if needed
        if st.session_state.get("shuffle_questions", True):
            random.shuffle(st.session_state.exam_questions)

        st.rerun()

    def _show_exam_details(self, exam: Dict[str, Any]):
        """Show exam details modal"""
        with st.expander(f"📋 Chi tiết: {exam['title']}", expanded=True):
            is_mobile = self._is_mobile_device()

            # Get statistics
            exam_results = [r for r in db.get_user_results("") if r.get("exam_id") == exam["id"]]

            if is_mobile:
                # Mobile layout
                st.info(f"**Số câu hỏi:** {len(exam['questions'])}")
                st.info(f"**Người tạo:** {exam.get('created_by', 'Unknown')}")
                created_at = datetime.fromisoformat(exam["created_at"])
                st.info(f"**Ngày tạo:** {created_at.strftime('%d/%m/%Y %H:%M')}")

                if exam.get("source"):
                    source_names = {"AI": "🤖 AI Generation", "RAG": "📚 RAG from Documents", "Manual": "✍️ Manual Creation"}
                    st.info(f"**Nguồn:** {source_names.get(exam['source'], exam['source'])}")

                # Statistics
                st.info(f"**Lượt thi:** {len(exam_results)}")
                if exam_results:
                    avg_score = sum(r["score"] for r in exam_results) / len(exam_results)
                    st.info(f"**Điểm TB:** {avg_score:.1f}%")
                    pass_rate = sum(1 for r in exam_results if r["score"] >= 60) / len(exam_results) * 100
                    st.info(f"**Tỷ lệ đậu:** {pass_rate:.1f}%")
            else:
                # Desktop layout
                col1, col2 = st.columns(2)
                with col1:
                    st.info(f"**Số câu hỏi:** {len(exam['questions'])}")
                    st.info(f"**Người tạo:** {exam.get('created_by', 'Unknown')}")
                    created_at = datetime.fromisoformat(exam["created_at"])
                    st.info(f"**Ngày tạo:** {created_at.strftime('%d/%m/%Y %H:%M')}")

                    if exam.get("source"):
                        source_names = {"AI": "🤖 AI Generation", "RAG": "📚 RAG from Documents", "Manual": "✍️ Manual Creation"}
                        st.info(f"**Nguồn:** {source_names.get(exam['source'], exam['source'])}")

                with col2:
                    st.info(f"**Lượt thi:** {len(exam_results)}")
                    if exam_results:
                        avg_score = sum(r["score"] for r in exam_results) / len(exam_results)
                        st.info(f"**Điểm TB:** {avg_score:.1f}%")
                        pass_rate = sum(1 for r in exam_results if r["score"] >= 60) / len(exam_results) * 100
                        st.info(f"**Tỷ lệ đậu:** {pass_rate:.1f}%")

            # Export options
            st.markdown("---")
            render_export_options(exam)

            # Preview questions
            st.subheader("📝 Xem trước câu hỏi")
            for i, q in enumerate(exam["questions"][:3], 1):
                difficulty_emoji = {"easy": "🟢", "medium": "🟡", "hard": "🔴"}
                difficulty = q.get("difficulty", "medium")

                st.write(f"**{difficulty_emoji.get(difficulty, '⚪')} Câu {i}:** {q['question']}")
                for j, option in enumerate(q["options"]):
                    marker = "✅" if j == q["correct"] else "⭕"
                    st.write(f"   {marker} {chr(65+j)}) {option}")

                if q.get("explanation"):
                    st.info(f"💡 {q['explanation']}")

                # Show source docs for RAG questions
                if q.get("source_docs"):
                    st.caption(f"📚 Nguồn: {', '.join(q['source_docs'])}")

                st.write("")

            if len(exam["questions"]) > 3:
                st.caption(f"... và {len(exam['questions']) - 3} câu hỏi khác")

    def render_taking_exam(self, user: Dict[str, Any]):
        """Enhanced exam taking interface with mobile support"""
        if not st.session_state.get("exam_taking"):
            st.error("❌ Không có phiên thi đang diễn ra")
            return

        questions = st.session_state.exam_questions
        answers = st.session_state.user_answers
        is_mobile = st.session_state.get("mobile_mode", False)

        # Header with layout switcher
        self._render_exam_header(is_mobile)

        # Progress bar
        progress = len(answers) / len(questions) if questions else 0
        st.progress(progress, text=f"Hoàn thành: {len(answers)}/{len(questions)} câu")

        # Render based on layout mode
        layout_mode = st.session_state.get("exam_layout", "single")
        if layout_mode == "single" or is_mobile:
            self._render_single_question_layout(questions, answers, user)
        else:
            self._render_scroll_layout(questions, answers, user)

    def _render_exam_header(self, is_mobile: bool):
        """Render exam header with real-time timer"""
        if is_mobile:
            # Mobile: vertical layout
            st.title(f"✍️ {st.session_state.exam_title}")
            
            # Real-time timer placeholder
            timer_placeholder = st.empty()
            self._update_realtime_timer(timer_placeholder)
            
        else:
            # Desktop: horizontal layout
            col1, col2, col3 = st.columns([2, 1, 1])

            with col1:
                st.title(f"✍️ {st.session_state.exam_title}")

            with col2:
                layout_mode = st.selectbox(
                    "📋 Layout:",
                    ["single", "scroll"],
                    format_func=lambda x: "Từng câu" if x == "single" else "Tất cả câu",
                    key="exam_layout_selector"
                )
                st.session_state.exam_layout = layout_mode

            with col3:
                # Real-time timer placeholder
                timer_placeholder = st.empty()
                self._update_realtime_timer(timer_placeholder)

    def _update_realtime_timer(self, placeholder):
        """Update real-time timer"""
        try:
            start_time = datetime.fromisoformat(st.session_state.exam_start_time)
            elapsed = (datetime.now() - start_time).total_seconds()
            
            # Format time
            hours = int(elapsed // 3600)
            minutes = int((elapsed % 3600) // 60)
            seconds = int(elapsed % 60)
            
            if hours > 0:
                time_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
            else:
                time_str = f"{minutes:02d}:{seconds:02d}"
            
            # Color coding based on time
            if elapsed > 3600:  # Over 1 hour
                color = "red"
            elif elapsed > 1800:  # Over 30 minutes
                color = "orange"
            else:
                color = "green"
            
            # Update placeholder with real-time timer
            placeholder.markdown(f"""
            <div style="
                text-align: center;
                font-size: 24px;
                font-weight: bold;
                color: {color};
                background: white;
                padding: 10px;
                border-radius: 8px;
                border: 2px solid {color};
            ">
                ⏱️ {time_str}
            </div>
            """, unsafe_allow_html=True)
            
        except Exception as e:
            placeholder.error(f"Timer error: {e}")

    def _render_single_question_layout(self, questions: List[Dict[str, Any]], answers: Dict[str, int], user: Dict[str, Any]):
        """Render single question layout"""
        current_idx = st.session_state.get("current_question", 0)

        if current_idx >= len(questions):
            current_idx = 0
            st.session_state.current_question = 0

        current_q = questions[current_idx]

        # Current question with container
        with st.container():
            # Question header with difficulty indicator
            difficulty_emoji = {"easy": "🟢", "medium": "🟡", "hard": "🔴"}
            difficulty = current_q.get("difficulty", "medium")

            st.markdown(f"### {difficulty_emoji.get(difficulty, '⚪')} Câu {current_idx + 1}")
            st.markdown(f"**{current_q['question']}**")

            # Answer options
            options = [f"{chr(65+i)}) {option}" for i, option in enumerate(current_q["options"])]

            selected = st.radio(
                "Chọn đáp án:",
                options=range(len(options)),
                format_func=lambda x: options[x],
                index=answers.get(current_idx),
                key=f"single_q_{current_idx}"
            )

            # Save answer
            if selected is not None:
                st.session_state.user_answers[current_idx] = selected

            # Navigation
            self._render_question_navigation(questions, answers, current_idx, "single")

            # Action buttons
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                if current_idx > 0 and st.button("⬅️ Câu trước", key="nav_prev_single"):
                    st.session_state.current_question -= 1
                    st.rerun()

            with col2:
                if current_idx < len(questions) - 1 and st.button("Câu sau ➡️", key="nav_next_single"):
                    st.session_state.current_question += 1
                    st.rerun()

            with col3:
                if st.button("📋 Tổng quan", key="overview_single"):
                    self._show_exam_overview()

            with col4:
                if st.button("🏁 Nộp bài", key="submit_single", type="primary"):
                    self._submit_exam(user)

    def _render_scroll_layout(self, questions: List[Dict[str, Any]], answers: Dict[str, int], user: Dict[str, Any]):
        """Render scroll layout (all questions in one page)"""

        # Action buttons at top
        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("📋 Tổng quan", key="overview_scroll"):
                self._show_exam_overview()

        with col2:
            if st.button("🔝 Về đầu trang", key="scroll_top"):
                st.rerun()

        with col3:
            if st.button("🏁 Nộp bài", key="submit_scroll", type="primary"):
                self._submit_exam(user)

        st.markdown("---")

        # All questions in scrollable container
        for i, question in enumerate(questions):
            with st.container():
                # Question header with anchor
                col1, col2 = st.columns([4, 1])

                with col1:
                    answered_indicator = "✅" if i in answers else "❓"
                    difficulty_emoji = {"easy": "🟢", "medium": "🟡", "hard": "🔴"}
                    difficulty = question.get("difficulty", "medium")

                    st.markdown(f"### {answered_indicator} {difficulty_emoji.get(difficulty, '⚪')} Câu {i + 1}")

                with col2:
                    # Jump to question button
                    if st.button("📌", key=f"jump_to_{i}", help=f"Đánh dấu câu {i+1}"):
                        pass  # Already at this question

                # Question content
                st.markdown(f"**{question['question']}**")

                # Answer options
                options = [f"{chr(65+j)}) {option}" for j, option in enumerate(question["options"])]

                selected = st.radio(
                    f"Chọn đáp án cho câu {i + 1}:",
                    options=range(len(options)),
                    format_func=lambda x, opts=options: opts[x],
                    index=answers.get(i),
                    key=f"scroll_q_{i}",
                    label_visibility="collapsed"
                )

                # Save answer
                if selected is not None:
                    st.session_state.user_answers[i] = selected

                st.markdown("---")

        # Bottom navigation and final submit
        self._render_final_submit_section(questions, answers, user)

    def _render_question_navigation(self, questions: List[Dict[str, Any]], answers: Dict[str, int], current_idx: int, layout_mode: str):
        """Question navigation with unique keys - FIXED"""
        st.markdown("### 🗂️ Điều hướng câu hỏi")

        # Grid layout responsive
        cols_per_row = 10
        rows = (len(questions) + cols_per_row - 1) // cols_per_row

        for row in range(rows):
            cols = st.columns(cols_per_row)
            
            for col_idx in range(cols_per_row):
                q_idx = row * cols_per_row + col_idx
                
                if q_idx >= len(questions):
                    break

                with cols[col_idx]:
                    # Button styling
                    if q_idx in answers:
                        if q_idx == current_idx and layout_mode == "single":
                            button_style = "primary"
                            label = f"✅ {q_idx + 1}"
                        else:
                            button_style = "secondary" 
                            label = f"✅ {q_idx + 1}"
                    else:
                        if q_idx == current_idx and layout_mode == "single":
                            button_style = "primary"
                            label = f"📍 {q_idx + 1}"
                        else:
                            button_style = "secondary"
                            label = f"❓ {q_idx + 1}"

                    if st.button(label, key=f"nav_{layout_mode}_{q_idx}_{row}", type=button_style, use_container_width=True):
                        if layout_mode == "single":
                            st.session_state.current_question = q_idx
                            st.rerun()

    def _render_final_submit_section(self, questions: List[Dict], answers: Dict, user: Dict):
        """Render final submission section"""
        st.markdown("### 🎯 Hoàn thành bài thi")

        # Summary
        answered = len(answers)
        total = len(questions)
        remaining = total - answered

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("📝 Tổng câu", total)
        with col2:
            st.metric("✅ Đã làm", answered)
        with col3:
            st.metric("❓ Còn lại", remaining)
        with col4:
            progress_pct = (answered / total * 100) if total > 0 else 0
            st.metric("📊 Tiến độ", f"{progress_pct:.1f}%")

        # Final submit
        if remaining > 0:
            st.warning(f"⚠️ Bạn còn {remaining} câu chưa trả lời!")
            confirm_submit = st.checkbox("Tôi hiểu và muốn nộp bài với các câu chưa làm")

            if confirm_submit and st.button("🏁 Xác nhận nộp bài", key="final_submit_scroll", type="primary", use_container_width=True):
                self._submit_exam(user)
        else:
            st.success("🎉 Bạn đã hoàn thành tất cả câu hỏi!")
            if st.button("🏁 Nộp bài hoàn thành", key="complete_submit_scroll", type="primary", use_container_width=True):
                self._submit_exam(user)

    def _show_exam_overview(self):
        """Show exam overview"""
        with st.expander("📋 Tổng quan bài thi", expanded=True):
            questions = st.session_state.exam_questions
            answers = st.session_state.user_answers

            answered = len(answers)
            total = len(questions)

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("📝 Tổng câu", total)

            with col2:
                st.metric("✅ Đã làm", answered)

            with col3:
                remaining = total - answered
                st.metric("❓ Còn lại", remaining)

            # Progress bar
            progress = answered / total if total > 0 else 0
            st.progress(progress, text=f"Tiến độ: {progress*100:.1f}%")

            # Quick navigation to unanswered questions
            unanswered = [i+1 for i in range(total) if i not in answers]
            if unanswered:
                st.warning(f"📝 Câu chưa làm: {', '.join(map(str, unanswered[:10]))}")
                if len(unanswered) > 10:
                    st.caption(f"... và {len(unanswered) - 10} câu khác")

    def _submit_exam(self, user: Dict[str, Any]):
        """Submit and score exam"""
        questions = st.session_state.exam_questions
        answers = st.session_state.user_answers

        # Check if all questions answered
        unanswered = len(questions) - len(answers)
        if unanswered > 0:
            if not st.checkbox(f"⚠️ Xác nhận nộp bài ({unanswered} câu chưa làm)", key="confirm_submit_final"):
                st.warning(f"Bạn còn {unanswered} câu chưa trả lời!")
                return

        # Calculate score
        score_data = calculate_score(questions, answers)

        # Calculate time taken
        start_time = datetime.fromisoformat(st.session_state.exam_start_time)
        time_taken = int((datetime.now() - start_time).total_seconds())

        # Save result
        result_data = {
            "exam_id": st.session_state.current_exam_id,
            "username": user["username"],
            "score": score_data["percentage"],
            "correct": score_data["correct"],
            "total": score_data["total"],
            "answers": answers,
            "time_taken": time_taken
        }

        result_id = db.create_result(result_data)

        # Clear exam session
        exam_session_keys = [
            "exam_taking", "current_exam_id", "exam_questions",
            "user_answers", "current_question", "exam_start_time",
            "exam_title", "exam_layout"
        ]

        for key in exam_session_keys:
            if key in st.session_state:
                del st.session_state[key]

        # Show results
        self._show_exam_results(result_id, score_data, time_taken)

    def _show_exam_results(self, result_id: int, score_data: Dict[str, Any], time_taken: int):
        """Show exam results with enhanced analytics"""
        # Celebration effects
        if score_data["percentage"] >= 60:
            st.balloons()
        else:
            st.snow()

        st.title("🏆 Kết Quả Bài Thi")

        # Results summary
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("📝 Tổng câu", score_data["total"])

        with col2:
            st.metric("✅ Câu đúng", score_data["correct"])

        with col3:
            st.metric("📊 Điểm số", f"{score_data['percentage']:.1f}%")

        with col4:
            st.metric("⏱️ Thời gian", format_time(time_taken))

        # Grade and status
        grade = get_grade_text(score_data["percentage"])
        status = "✅ Đậu" if score_data["percentage"] >= 60 else "❌ Rớt"

        col1, col2 = st.columns(2)

        with col1:
            st.metric("🎯 Kết quả", status)

        with col2:
            st.metric("📈 Xếp loại", grade)

        # Progress bar
        st.progress(score_data["percentage"] / 100)

        # Motivational message
        self._show_motivational_message(score_data["percentage"])

        # Performance analysis if ML is available
        if self.ml:
            self._show_performance_analysis(score_data)

        # Action buttons
        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("📊 Xem chi tiết", key="view_result_details", type="primary", use_container_width=True):
                st.session_state.show_result_details = result_id
                st.rerun()

        with col2:
            if st.button("🔄 Thi lại", key="retake_exam", use_container_width=True):
                st.session_state.current_page = "📚 Bài Thi"
                st.rerun()

        with col3:
            if st.button("🏠 Về Dashboard", key="return_dashboard", use_container_width=True):
                st.session_state.current_page = "🏠 Dashboard"
                st.rerun()

    def _show_motivational_message(self, percentage: float):
        """Show motivational message based on score"""
        if percentage >= 90:
            st.success("🎉 Xuất sắc! Bạn đã thành thạo chủ đề này!")
        elif percentage >= 80:
            st.success("👍 Rất tốt! Hãy tiếp tục phát huy!")
        elif percentage >= 70:
            st.success("😊 Tốt lắm! Cố gắng cải thiện thêm nhé!")
        elif percentage >= 60:
            st.info("✅ Đậu rồi! Hãy ôn tập để đạt điểm cao hơn!")
        else:
            st.warning("💪 Chưa đạt! Đừng nản lòng, hãy ôn tập và thử lại!")

    def _show_performance_analysis(self, score_data: Dict[str, Any]):
        """Show ML-powered performance analysis"""
        try:
            st.subheader("🤖 Phân Tích Hiệu Suất")

            # Compare with predictions
            username = st.session_state.get("user", {}).get("username", "")
            if username:
                prediction = self.ml.predict_user_score(username)
                if prediction["prediction"]:
                    actual_score = score_data["percentage"]
                    predicted_score = prediction["prediction"]
                    difference = actual_score - predicted_score

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("🎯 Dự đoán", f"{predicted_score:.1f}%")
                    with col2:
                        st.metric("📊 Thực tế", f"{actual_score:.1f}%")
                    with col3:
                        delta_color = "normal" if abs(difference) <= 5 else "inverse" if difference < 0 else "normal"
                        st.metric("📈 Chênh lệch", f"{difference:+.1f}%", delta_color=delta_color)

                    if abs(difference) <= 5:
                        st.info("🎯 Dự đoán rất chính xác! AI hiểu rõ năng lực của bạn.")
                    elif difference > 5:
                        st.success("🚀 Bạn đã vượt qua dự đoán! Tiến bộ rất tốt!")
                    else:
                        st.warning("📚 Cần ôn tập thêm để đạt được tiềm năng dự đoán.")

        except Exception as e:
            logging.error(f"Performance analysis error: {e}")

    def render_create_exam(self, user: Dict[str, Any]):
        """Enhanced exam creation với workflow mới"""
        st.title("📝 Tạo Đề Thi Thông Minh")

        # Check for mobile
        is_mobile = self._is_mobile_device()

        # Tab layout mới: gộp Knowledge Base + RAG
        tabs = st.tabs([
            "🤖 AI Generation", 
            "✍️ Manual", 
            "📚 Knowledge Base & RAG"
        ])

        with tabs[0]:  # AI Generation
            self._render_ai_creation(user, is_mobile)
        with tabs[1]:  # Manual  
            self._render_manual_creation(user, is_mobile)
        with tabs[2]:  # Knowledge Base & RAG - Combined
            self._render_combined_knowledge_rag(user, is_mobile)

    def _render_combined_knowledge_rag(self, user: Dict[str, Any], is_mobile: bool):
        """Combined Knowledge Base management and RAG question generation"""
        
        # Check RAG availability
        if not self.rag or not self.rag.is_available():
            st.error("❌ RAG system không khả dụng")
            st.info("🔧 **Cách khắc phục:**\n"
                   "1. Kiểm tra OpenAI API key trong secrets.toml\n"
                   "2. Restart ứng dụng")
            
            # Still show upload option for debugging
            if st.button("🔄 Thử Upload (Debug Mode)", key="debug_upload"):
                st.session_state.force_upload_tab = True
                st.rerun()
            return

        # Sub-tabs within Knowledge Base
        kb_subtabs = st.tabs(["📁 Quản Lý Tài Liệu", "📤 Upload Tài Liệu", "🔍 Tìm Kiếm"])
        
        with kb_subtabs[0]:  # Document Management
            self._render_documents_with_rag_creation(user, is_mobile)
            
        with kb_subtabs[1]:  # Upload Documents
            self._render_upload_with_immediate_rag(user, is_mobile)
            
        with kb_subtabs[2]:  # Search
            self._render_search_with_rag_creation(user, is_mobile)

    def _render_documents_with_rag_creation(self, user: Dict[str, Any], is_mobile: bool):
        """Document management with immediate RAG question creation"""
        
        # Get documents and stats
        try:
            stats = self.rag.get_document_stats(user["username"]) if self.rag else {}
            docs = db.get_documents(user["username"])
            
            # Stats display - responsive layout
            if is_mobile:
                # Mobile: 2x2 grid
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("📄 Tài liệu", stats.get("total_documents", len(docs)))
                    st.metric("🔍 Tìm kiếm", stats.get("total_searches", 0))
                with col2:
                    st.metric("📝 Chunks", stats.get("total_chunks", 0))
                    st.metric("📊 Status", "🟢 Online" if self.rag and self.rag.is_available() else "🔴 Offline")
            else:
                # Desktop: 3 columns
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("📄 Tài liệu", stats.get("total_documents", len(docs)))
                with col2:
                    st.metric("📝 Chunks", stats.get("total_chunks", 0))
                with col3:
                    st.metric("🔍 Tìm kiếm", stats.get("total_searches", 0))

            # Documents list
            if docs:
                st.subheader(f"📚 Tài Liệu Của Bạn ({len(docs)})")
                
                for doc in docs:
                    with st.container():
                        # Parse metadata safely
                        metadata = {}
                        try:
                            if 'metadata' in doc:
                                metadata = json.loads(doc['metadata'])
                        except:
                            pass

                        if is_mobile:
                            # Mobile: vertical layout
                            st.write(f"📄 **{doc['title']}**")
                            if metadata.get('subject'):
                                st.caption(f"📚 {metadata.get('subject')} • 🏷️ {metadata.get('tags', 'No tags')}")
                            
                            created = datetime.fromisoformat(doc['created_at'])
                            st.caption(f"📅 {created.strftime('%d/%m/%Y')}")
                            
                            # Action buttons - full width
                            col1, col2 = st.columns(2)
                            with col1:
                                if st.button(
                                    "🎯 Tạo đề thi", 
                                    key=f"rag_create_mobile_{doc['id']}", 
                                    use_container_width=True
                                ):
                                    st.session_state[f"show_rag_form_{doc['id']}"] = True
                                    st.rerun()
                            with col2:
                                if st.button(
                                    "🗑️ Xóa", 
                                    key=f"delete_mobile_{doc['id']}", 
                                    use_container_width=True
                                ):
                                    if self._delete_document_with_confirm(doc['id'], doc['title'], user):
                                        st.success(f"✅ Đã xóa '{doc['title']}'")
                                        st.rerun()
                        else:
                            # Desktop: horizontal layout
                            col1, col2, col3 = st.columns([4, 2, 1])
                            
                            with col1:
                                st.write(f"📄 **{doc['title']}**")
                                if metadata.get('subject'):
                                    st.caption(f"📚 {metadata.get('subject')} • 🏷️ {metadata.get('tags', 'No tags')}")
                            
                            with col2:
                                created = datetime.fromisoformat(doc['created_at'])
                                st.caption(f"📅 {created.strftime('%d/%m/%Y')}")
                            
                            with col3:
                                # Tạo đề thi từ tài liệu button
                                if st.button(
                                    "🎯", 
                                    key=f"rag_create_{doc['id']}", 
                                    help="Tạo đề thi từ tài liệu này"
                                ):
                                    st.session_state[f"show_rag_form_{doc['id']}"] = True
                                    st.rerun()
                        
                        # Show RAG form if requested
                        if st.session_state.get(f"show_rag_form_{doc['id']}", False):
                            self._render_rag_creation_form(doc, user, is_mobile)
                        
                        st.markdown("---")
            else:
                st.info("📭 Chưa có tài liệu nào. Hãy upload tài liệu mới!")
                
        except Exception as e:
            st.error(f"❌ Lỗi hiển thị tài liệu: {e}")
            logging.error(f"Documents display error: {e}")

    def _render_rag_creation_form(self, doc: Dict, user: Dict, is_mobile: bool):
        """Inline RAG question creation form - responsive with unique keys"""
        
        st.markdown(f"### 🎯 Tạo Đề Thi Từ: {doc['title']}")
        
        # Unique form key using timestamp + user + doc ID
        unique_key = f"rag_form_{doc['id']}_{user['username']}_{int(time.time())}"
        
        with st.form(unique_key, clear_on_submit=False):
            if is_mobile:
                # Mobile: vertical form
                exam_title = st.text_input(
                    "📚 Tiêu đề đề thi:",
                    value=f"Đề thi - {doc['title']}",
                    key=f"rag_title_{doc['id']}_{user['username']}"
                )
                
                topic = st.text_input(
                    "🎯 Chủ đề cụ thể:",
                    placeholder="VD: Phương trình bậc hai, Lịch sử Việt Nam...",
                    key=f"rag_topic_{doc['id']}_{user['username']}"
                )
                
                num_questions = st.number_input(
                    "❓ Số câu hỏi:",
                    min_value=5, max_value=20, value=10,
                    key=f"rag_num_{doc['id']}_{user['username']}"
                )
                
                difficulty = st.selectbox(
                    "⚡ Độ khó:",
                    ["easy", "medium", "hard"],
                    index=1,
                    format_func=lambda x: {"easy": "🟢 Dễ", "medium": "🟡 Trung bình", "hard": "🔴 Khó"}[x],
                    key=f"rag_diff_{doc['id']}_{user['username']}"
                )
                
                language = st.selectbox(
                    "🌐 Ngôn ngữ:",
                    ["vi", "en"],
                    format_func=lambda x: {"vi": "🇻🇳 Tiếng Việt", "en": "🇺🇸 English"}[x],
                    key=f"rag_lang_{doc['id']}_{user['username']}"
                )
                
                include_explanation = st.checkbox(
                    "💡 Thêm giải thích",
                    value=True,
                    key=f"rag_explain_{doc['id']}_{user['username']}"
                )
            else:
                # Desktop: two-column form
                col1, col2 = st.columns(2)
                
                with col1:
                    exam_title = st.text_input(
                        "📚 Tiêu đề đề thi:",
                        value=f"Đề thi - {doc['title']}",
                        key=f"rag_title_{doc['id']}_{user['username']}"
                    )
                    
                    topic = st.text_input(
                        "🎯 Chủ đề cụ thể:",
                        placeholder="VD: Phương trình bậc hai, Lịch sử Việt Nam...",
                        key=f"rag_topic_{doc['id']}_{user['username']}"
                    )
                    
                    num_questions = st.number_input(
                        "❓ Số câu hỏi:",
                        min_value=5, max_value=20, value=10,
                        key=f"rag_num_{doc['id']}_{user['username']}"
                    )
                
                with col2:
                    difficulty = st.selectbox(
                        "⚡ Độ khó:",
                        ["easy", "medium", "hard"],
                        index=1,
                        format_func=lambda x: {"easy": "🟢 Dễ", "medium": "🟡 Trung bình", "hard": "🔴 Khó"}[x],
                        key=f"rag_diff_{doc['id']}_{user['username']}"
                    )
                    
                    language = st.selectbox(
                        "🌐 Ngôn ngữ:",
                        ["vi", "en"],
                        format_func=lambda x: {"vi": "🇻🇳 Tiếng Việt", "en": "🇺🇸 English"}[x],
                        key=f"rag_lang_{doc['id']}_{user['username']}"
                    )
                    
                    include_explanation = st.checkbox(
                        "💡 Thêm giải thích",
                        value=True,
                        key=f"rag_explain_{doc['id']}_{user['username']}"
                    )
            
            # Action buttons
            col1, col2 = st.columns(2)
            
            with col1:
                submitted = st.form_submit_button(
                    "🚀 Tạo Đề Thi", 
                    type="primary", 
                    use_container_width=True
                )
            
            with col2:
                cancel = st.form_submit_button(
                    "❌ Hủy", 
                    use_container_width=True
                )
            
            if cancel:
                st.session_state[f"show_rag_form_{doc['id']}"] = False
                st.rerun()
            
            if submitted:
                if not exam_title.strip():
                    st.error("❌ Vui lòng nhập tiêu đề đề thi")
                    return
                
                if not topic.strip():
                    st.error("❌ Vui lòng nhập chủ đề cụ thể")
                    return
                
                # Create RAG questions
                with st.spinner("🤖 Đang tạo câu hỏi từ tài liệu..."):
                    try:
                        questions = self.rag.generate_rag_questions(
                            topic=topic,
                            num_questions=num_questions,
                            difficulty=difficulty,
                            username=user["username"],
                            doc_id=doc['id']
                        )
                        
                        if questions:
                            # Adjust for language and explanation
                            for q in questions:
                                if not include_explanation:
                                    q["explanation"] = None
                                q["language"] = language
                            
                            # Clear form state
                            st.session_state[f"show_rag_form_{doc['id']}"] = False
                            
                            # Show success and preview - FIX: Add user parameter
                            st.success(f"✅ Đã tạo {len(questions)} câu hỏi từ tài liệu!")
                            self._show_exam_preview(questions, exam_title, "RAG", user)
                            
                            st.rerun()
                        else:
                            st.error("❌ Không thể tạo câu hỏi từ tài liệu này")
                            
                    except Exception as e:
                        st.error(f"❌ Lỗi tạo câu hỏi: {str(e)}")
                        logging.error(f"RAG question generation error: {e}")

    def _render_upload_with_immediate_rag(self, user: Dict[str, Any], is_mobile: bool):
        """Upload documents with immediate RAG option - responsive"""
        
        st.subheader("📤 Upload Tài Liệu & Tạo Đề Thi")
        
        # Upload form (use existing method with mobile support)
        if hasattr(self, '_render_upload_form_inline'):
            self._render_upload_form_inline(user)
        else:
            # Simple upload form fallback
            with st.form("simple_upload_form"):
                st.markdown("### 📁 Upload Tài Liệu")
                
                title = st.text_input("📚 Tiêu đề:", placeholder="VD: Giáo trình Toán 12")
                uploaded_file = st.file_uploader("Chọn file:", type=['txt', 'pdf', 'docx'])
                
                if st.form_submit_button("📤 Upload", type="primary"):
                    if title.strip() and uploaded_file:
                        try:
                            # Simple text processing
                            if uploaded_file.type == "text/plain":
                                content = str(uploaded_file.read(), "utf-8")
                                
                                if len(content.strip()) >= 100:
                                    # Add to knowledge base
                                    metadata = {'title': title, 'file_type': 'text/plain'}
                                    
                                    if self.rag and self.rag.add_document(title, content, user["username"], metadata):
                                        st.success("✅ Upload thành công!")
                                        st.rerun()
                                    else:
                                        st.error("❌ Lỗi upload")
                                else:
                                    st.error("❌ Nội dung quá ngắn")
                            else:
                                st.warning("⚠️ Hiện chỉ hỗ trợ file text (.txt)")
                        except Exception as e:
                            st.error(f"❌ Lỗi: {e}")
                    else:
                        st.error("❌ Vui lòng nhập đầy đủ thông tin")
        
        # Recently uploaded documents
        try:
            recent_docs = db.get_documents(user["username"])[:3]  # Last 3 uploads
            
            if recent_docs:
                st.subheader("📚 Tài Liệu Gần Đây")
                for doc in recent_docs:
                    if is_mobile:
                        # Mobile layout
                        st.write(f"📄 **{doc['title']}**")
                        created = datetime.fromisoformat(doc['created_at'])
                        st.caption(f"📅 {created.strftime('%d/%m/%Y %H:%M')}")
                        
                        if st.button(f"🎯 Tạo đề thi", key=f"quick_rag_mobile_{doc['id']}", use_container_width=True):
                            st.session_state[f"show_rag_form_{doc['id']}"] = True
                            st.rerun()
                    else:
                        # Desktop layout
                        col1, col2 = st.columns([3, 1])
                        
                        with col1:
                            st.write(f"📄 **{doc['title']}**")
                            created = datetime.fromisoformat(doc['created_at'])
                            st.caption(f"📅 {created.strftime('%d/%m/%Y %H:%M')}")
                        
                        with col2:
                            if st.button(f"🎯 Tạo đề", key=f"quick_rag_{doc['id']}"):
                                st.session_state[f"show_rag_form_{doc['id']}"] = True
                                st.rerun()
                    
                    # Show form if requested
                    if st.session_state.get(f"show_rag_form_{doc['id']}", False):
                        self._render_rag_creation_form(doc, user, is_mobile)
                        
                    st.markdown("---")
        except Exception as e:
            logging.error(f"Recent documents error: {e}")

    def _render_search_with_rag_creation(self, user: Dict[str, Any], is_mobile: bool):
        """Search documents with RAG creation option - responsive"""
        
        st.subheader("🔍 Tìm Kiếm & Tạo Câu Hỏi")
        
        if not self.rag or not self.rag.is_available():
            st.warning("⚠️ Tính năng tìm kiếm cần RAG system hoạt động")
            return
        
        search_query = st.text_input(
            "Tìm kiếm nội dung:",
            placeholder="VD: phương trình bậc hai, lịch sử Việt Nam...",
            key="search_for_rag"
        )
        
        if search_query and len(search_query) >= 3:
            with st.spinner("🔍 Đang tìm kiếm..."):
                try:
                    results = self.rag.search_similar(search_query, n_results=5, username=user["username"])
                    
                    if results:
                        st.success(f"✅ Tìm thấy {len(results)} kết quả phù hợp")
                        
                        # Quick create from search
                        if st.button("🚀 Tạo đề thi từ kết quả tìm kiếm", type="primary", use_container_width=is_mobile):
                            st.session_state.show_search_rag_form = True
                            st.session_state.search_results = results
                            st.rerun()
                        
                        # Show search RAG form
                        if st.session_state.get('show_search_rag_form', False):
                            self._render_search_rag_form(search_query, user, is_mobile)
                        
                        # Display results
                        for i, result in enumerate(results):
                            similarity = result.get("similarity", 0) * 100
                            metadata = result.get("metadata", {})
                            
                            with st.expander(f"**{i+1}. {metadata.get('title', 'Không có tiêu đề')}** ({similarity:.1f}% phù hợp)"):
                                st.write("**Nội dung:**")
                                st.info(result.get("content", ""))
                    else:
                        st.warning("❓ Không tìm thấy kết quả phù hợp")
                        
                except Exception as e:
                    st.error(f"❌ Lỗi tìm kiếm: {str(e)}")

    def _render_search_rag_form(self, search_query: str, user: Dict, is_mobile: bool):
        """RAG form for search results - responsive with unique keys"""
        
        st.markdown("### 🎯 Tạo Đề Thi Từ Kết Quả Tìm Kiếm")
        
        # Unique form key
        unique_key = f"search_rag_form_{user['username']}_{int(time.time())}"
        
        with st.form(unique_key):
            if is_mobile:
                # Mobile: vertical form
                exam_title = st.text_input(
                    "📚 Tiêu đề đề thi:",
                    value=f"Đề thi - {search_query}",
                    key=f"search_title_{user['username']}"
                )
                
                num_questions = st.number_input(
                    "❓ Số câu hỏi:",
                    min_value=5, max_value=15, value=8,
                    key=f"search_num_{user['username']}"
                )
                
                difficulty = st.selectbox(
                    "⚡ Độ khó:",
                    ["easy", "medium", "hard"],
                    index=1,
                    format_func=lambda x: {"easy": "🟢 Dễ", "medium": "🟡 Trung bình", "hard": "🔴 Khó"}[x],
                    key=f"search_diff_{user['username']}"
                )
                
                language = st.selectbox(
                    "🌐 Ngôn ngữ:",
                    ["vi", "en"],
                    format_func=lambda x: {"vi": "🇻🇳 Tiếng Việt", "en": "🇺🇸 English"}[x],
                    key=f"search_lang_{user['username']}"
                )
            else:
                # Desktop: two-column form
                col1, col2 = st.columns(2)
                
                with col1:
                    exam_title = st.text_input(
                        "📚 Tiêu đề đề thi:",
                        value=f"Đề thi - {search_query}",
                        key=f"search_title_{user['username']}"
                    )
                    
                    num_questions = st.number_input(
                        "❓ Số câu hỏi:",
                        min_value=5, max_value=15, value=8,
                        key=f"search_num_{user['username']}"
                    )
                
                with col2:
                    difficulty = st.selectbox(
                        "⚡ Độ khó:",
                        ["easy", "medium", "hard"],
                        index=1,
                        format_func=lambda x: {"easy": "🟢 Dễ", "medium": "🟡 Trung bình", "hard": "🔴 Khó"}[x],
                        key=f"search_diff_{user['username']}"
                    )
                    
                    language = st.selectbox(
                        "🌐 Ngôn ngữ:",
                        ["vi", "en"],
                        format_func=lambda x: {"vi": "🇻🇳 Tiếng Việt", "en": "🇺🇸 English"}[x],
                        key=f"search_lang_{user['username']}"
                    )
            
            col1, col2 = st.columns(2)
            
            with col1:
                submitted = st.form_submit_button("🚀 Tạo Đề Thi", type="primary", use_container_width=True)
            
            with col2:
                cancel = st.form_submit_button("❌ Hủy", use_container_width=True)
            
            if cancel:
                st.session_state.show_search_rag_form = False
                if 'search_results' in st.session_state:
                    del st.session_state.search_results
                st.rerun()
            
            if submitted and exam_title.strip():
                # Create questions from search results
                with st.spinner("🤖 Đang tạo câu hỏi..."):
                    try:
                        # Combine content from search results
                        combined_content = "\n\n".join([
                            result.get("content", "") 
                            for result in st.session_state.get('search_results', [])
                        ])
                        
                        questions = self.rag.generate_rag_questions(
                            topic=search_query,
                            num_questions=num_questions,
                            difficulty=difficulty,
                            username=user["username"],
                            chunk_content=combined_content[:3000]  # Limit content size
                        )
                        
                        if questions:
                            # Clear form state
                            st.session_state.show_search_rag_form = False
                            if 'search_results' in st.session_state:
                                del st.session_state.search_results
                            
                            st.success(f"✅ Đã tạo {len(questions)} câu hỏi!")
                            
                            # Show preview - FIX: Add user parameter
                            self._show_exam_preview(questions, exam_title, "RAG-Search", user)
                            
                        else:
                            st.error("❌ Không thể tạo câu hỏi từ kết quả tìm kiếm")
                            
                    except Exception as e:
                        st.error(f"❌ Lỗi tạo câu hỏi: {str(e)}")

    def _show_exam_preview(self, questions: List[Dict], title: str, source: str = "AI", user: Dict = None):
        """Enhanced exam preview with full editing capabilities"""
        
        # Get user from parameter or session state
        if user is None:
            user = st.session_state.get('user', {})
        
        # Initialize preview state
        if 'preview_exam' not in st.session_state:
            st.session_state.preview_exam = {
                'title': title,
                'questions': questions.copy(),
                'description': '',
                'difficulty': 'medium',
                'tags': '',
                'language': 'vi',
                'subject': '',
                'source': source,
                'user': user
            }
        
        exam_data = st.session_state.preview_exam
        
        st.markdown("---")
        st.subheader("📋 Xem Trước & Chỉnh Sửa Đề Thi")
        
        # Quick preview first
        with st.expander("👁️ Xem Nhanh Đề Thi", expanded=True):
            st.write(f"**📚 {exam_data['title']}**")
            st.write(f"**📊 Số câu:** {len(exam_data['questions'])} câu")
            st.write(f"**⚡ Độ khó:** {exam_data['difficulty']}")
            st.write(f"**🌐 Ngôn ngữ:** {exam_data['language']}")
            
            # Show first 3 questions preview
            st.subheader("📝 Câu Hỏi Mẫu:")
            for i, q in enumerate(exam_data['questions'][:3], 1):
                st.write(f"**Câu {i}:** {q['question']}")
                for j, option in enumerate(q['options']):
                    marker = "✅" if j == q['correct'] else "⭕"
                    st.write(f"   {marker} {chr(65+j)}) {option}")
                if q.get('explanation'):
                    st.info(f"💡 {q['explanation']}")
                st.write("")
            
            if len(exam_data['questions']) > 3:
                st.caption(f"... và {len(exam_data['questions']) - 3} câu hỏi khác")

        # Exam metadata editing
        with st.expander("⚙️ Chỉnh Sửa Thông Tin Đề Thi", expanded=False):
            col1, col2 = st.columns(2)
            
            with col1:
                new_title = st.text_input(
                    "📚 Tiêu đề đề thi:",
                    value=exam_data['title'],
                    key="preview_title_edit"
                )
                
                new_description = st.text_area(
                    "📝 Mô tả:",
                    value=exam_data['description'],
                    height=80,
                    key="preview_description_edit"
                )
                
                new_subject = st.text_input(
                    "📋 Môn học:",
                    value=exam_data['subject'],
                    placeholder="VD: Toán, Lý, Hóa, Văn...",
                    key="preview_subject_edit"
                )
            
            with col2:
                new_difficulty = st.selectbox(
                    "⚡ Độ khó:",
                    ["easy", "medium", "hard"],
                    index=["easy", "medium", "hard"].index(exam_data['difficulty']),
                    format_func=lambda x: {"easy": "🟢 Dễ", "medium": "🟡 Trung bình", "hard": "🔴 Khó"}[x],
                    key="preview_difficulty_edit"
                )
                
                new_language = st.selectbox(
                    "🌐 Ngôn ngữ:",
                    ["vi", "en"],
                    index=["vi", "en"].index(exam_data['language']),
                    format_func=lambda x: {"vi": "🇻🇳 Tiếng Việt", "en": "🇺🇸 English"}[x],
                    key="preview_language_edit"
                )
                
                new_tags = st.text_input(
                    "🏷️ Tags:",
                    value=exam_data['tags'],
                    placeholder="tag1, tag2, tag3",
                    key="preview_tags_edit"
                )
            
            # Update exam data
            if st.button("💾 Cập Nhật Thông Tin", key="update_exam_info_edit"):
                st.session_state.preview_exam.update({
                    'title': new_title,
                    'description': new_description,
                    'difficulty': new_difficulty,
                    'tags': new_tags,
                    'language': new_language,
                    'subject': new_subject
                })
                st.success("✅ Đã cập nhật thông tin đề thi")
                st.rerun()

        # Quick action buttons - simplified
        st.markdown("### 🎯 Thao Tác Nhanh")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("💾 Lưu Đề Thi", type="primary", key="save_exam_quick", use_container_width=True):
                if self._save_preview_exam(exam_data, user):
                    st.success("✅ Đã lưu đề thi thành công!")
                    st.balloons()
        
        with col2:
            if st.button("📚 Lưu & Làm Bài", key="save_and_take", use_container_width=True):
                exam_id = self._save_preview_exam(exam_data, user)
                if exam_id:
                    st.success("✅ Đã lưu đề thi!")
                    # Start exam immediately
                    if st.button("🚀 Bắt đầu làm bài", key="start_exam_now", type="primary"):
                        self._start_exam(exam_id, user)
        
        with col3:
            if st.button("👁️ Xem PDF", key="preview_pdf_quick", use_container_width=True):
                self._show_pdf_preview(exam_data)
        
        with col4:
            if st.button("❌ Hủy", key="cancel_preview_quick", use_container_width=True):
                del st.session_state.preview_exam
                st.rerun()

        # Advanced editing (optional)
        if st.checkbox("🔧 Chỉnh sửa chi tiết từng câu hỏi", key="advanced_edit_toggle"):
            st.subheader(f"📝 Chỉnh Sửa Chi Tiết ({len(exam_data['questions'])} câu)")
            
            # Add new question button
            if st.button("➕ Thêm Câu Hỏi Mới", key="add_new_question_detailed"):
                new_question = {
                    "question": "Câu hỏi mới cần chỉnh sửa",
                    "options": ["Đáp án A", "Đáp án B", "Đáp án C", "Đáp án D"],
                    "correct": 0,
                    "explanation": "",
                    "difficulty": exam_data['difficulty']
                }
                st.session_state.preview_exam['questions'].append(new_question)
                st.rerun()

            # Questions list with editing
            for i, question in enumerate(exam_data['questions']):
                with st.expander(f"❓ Câu {i+1}: {question['question'][:50]}...", expanded=False):
                    self._render_question_editor(i, question)

    def _save_preview_exam(self, exam_data: Dict, user: Dict) -> Optional[int]:
        """Save the previewed exam and return exam ID"""
        try:
            # Validate exam data
            if not exam_data['title'].strip():
                st.error("❌ Vui lòng nhập tiêu đề đề thi")
                return None
            
            if len(exam_data['questions']) < 1:
                st.error("❌ Đề thi phải có ít nhất 1 câu hỏi")
                return None
            
            # Create exam
            final_exam_data = {
                'title': exam_data['title'],
                'description': exam_data['description'],
                'questions': exam_data['questions'],
                'created_by': user.get('username', 'unknown'),
                'difficulty': exam_data['difficulty'],
                'source': exam_data['source'],
                'settings': {
                    'language': exam_data['language'],
                    'tags': exam_data['tags'],
                    'subject': exam_data['subject']
                }
            }
            
            exam_id = db.create_exam(final_exam_data)
            
            # Clear preview state
            del st.session_state.preview_exam
            
            return exam_id
            
        except Exception as e:
            st.error(f"❌ Lỗi lưu đề thi: {e}")
            logging.error(f"Save exam error: {e}")
            return None

    def _render_question_editor(self, question_index: int, question: Dict):
        """Render individual question editor with LaTeX support"""
        
        # Question text with LaTeX support
        st.markdown("**📝 Câu hỏi:**")
        question_text = st.text_area(
            "Nội dung câu hỏi (hỗ trợ LaTeX: $x^2 + y^2 = z^2$):",
            value=question['question'],
            height=100,
            key=f"q_text_{question_index}",
            help="Sử dụng $...$ cho inline math, $$...$$ cho display math"
        )
        
        # Show LaTeX preview if contains math
        if '$' in question_text:
            st.markdown("**🔬 Preview LaTeX:**")
            try:
                st.latex(question_text.replace('$', ''))
            except:
                st.write(question_text)
        
        # Answer options
        st.markdown("**📋 Đáp án:**")
        options = []
        for j in range(4):
            option_text = st.text_input(
                f"Đáp án {chr(65+j)}:",
                value=question['options'][j] if j < len(question['options']) else "",
                key=f"q_{question_index}_opt_{j}"
            )
            options.append(option_text)
        
        # Correct answer
        correct_answer = st.selectbox(
            "✅ Đáp án đúng:",
            [0, 1, 2, 3],
            index=question['correct'],
            format_func=lambda x: f"{chr(65+x)} - {options[x][:30]}..." if options[x] else f"Đáp án {chr(65+x)}",
            key=f"q_{question_index}_correct"
        )
        
        # Explanation
        explanation = st.text_area(
            "💡 Giải thích:",
            value=question.get('explanation', ''),
            height=60,
            key=f"q_{question_index}_explanation"
        )
        
        # Difficulty
        difficulty = st.selectbox(
            "⚡ Độ khó:",
            ["easy", "medium", "hard"],
            index=["easy", "medium", "hard"].index(question.get('difficulty', 'medium')),
            format_func=lambda x: {"easy": "🟢 Dễ", "medium": "🟡 Trung bình", "hard": "🔴 Khó"}[x],
            key=f"q_{question_index}_difficulty"
        )
        
        # Action buttons
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button(f"💾 Cập nhật", key=f"update_q_{question_index}"):
                # Update question in session state
                st.session_state.preview_exam['questions'][question_index] = {
                    'question': question_text,
                    'options': options,
                    'correct': correct_answer,
                    'explanation': explanation,
                    'difficulty': difficulty
                }
                st.success(f"✅ Đã cập nhật câu {question_index + 1}")
                st.rerun()
        
        with col2:
            if st.button(f"📋 Nhân bản", key=f"duplicate_q_{question_index}"):
                # Duplicate question
                new_question = question.copy()
                new_question['question'] += " (Bản sao)"
                st.session_state.preview_exam['questions'].append(new_question)
                st.success(f"✅ Đã nhân bản câu {question_index + 1}")
                st.rerun()
        
        with col3:
            if st.button(f"🗑️ Xóa", key=f"delete_q_{question_index}"):
                if len(st.session_state.preview_exam['questions']) > 1:
                    del st.session_state.preview_exam['questions'][question_index]
                    st.success(f"✅ Đã xóa câu {question_index + 1}")
                    st.rerun()
                else:
                    st.error("❌ Không thể xóa câu cuối cùng")

    def _show_pdf_preview(self, exam_data: Dict):
        """Show PDF preview of the exam"""
        try:
            from utils import create_html_exam
            
            # Create temporary exam object for preview
            temp_exam = {
                'title': exam_data['title'],
                'description': exam_data['description'],
                'questions': exam_data['questions'],
                'source': exam_data['source'],
                'created_by': st.session_state.get('user', {}).get('username', 'Preview')
            }
            
            html_content = create_html_exam(temp_exam)
            st.components.v1.html(html_content, height=600, scrolling=True)
            
        except Exception as e:
            st.error(f"❌ Lỗi tạo preview: {e}")

    def _delete_document_with_confirm(self, doc_id: int, doc_title: str, user: Dict) -> bool:
        """Delete document with confirmation"""
        try:
            if self.rag and self.rag.delete_document(doc_id, user["username"]):
                return True
            else:
                st.error("❌ Không thể xóa tài liệu")
                return False
        except Exception as e:
            st.error(f"❌ Lỗi xóa tài liệu: {str(e)}")
            return False

    def _render_ai_creation(self, user: Dict[str, Any], is_mobile: bool):
        """AI exam creation with mobile optimization"""
        st.subheader("🤖 Tạo Đề Thi Bằng AI")

        with st.form("ai_exam_form"):
            if is_mobile:
                # Mobile layout - vertical
                title = st.text_input("📚 Tiêu đề:", placeholder="VD: Kiểm tra Toán học")
                topic = st.text_area("🎯 Chủ đề:", placeholder="Mô tả chủ đề cần tạo câu hỏi", height=100)
                num_questions = st.number_input("❓ Số câu:", min_value=5, max_value=50, value=10)
                difficulty = st.selectbox("⚡ Độ khó:", ["easy", "medium", "hard"], index=1)
                description = st.text_area("📝 Mô tả:", height=80)
            else:
                # Desktop layout
                col1, col2 = st.columns(2)
                with col1:
                    title = st.text_input("📚 Tiêu đề:", placeholder="VD: Kiểm tra Toán học")
                    topic = st.text_area("🎯 Chủ đề:", placeholder="Mô tả chủ đề cần tạo câu hỏi", height=100)
                with col2:
                    num_questions = st.number_input("❓ Số câu:", min_value=5, max_value=50, value=10)
                    difficulty = st.selectbox("⚡ Độ khó:", ["easy", "medium", "hard"], index=1)
                    description = st.text_area("📝 Mô tả:", height=100)

            # Advanced options
            with st.expander("⚙️ Tùy chọn nâng cao"):
                col1, col2 = st.columns(2)
                with col1:
                    answer_count = st.slider("🔢 Số đáp án mỗi câu:", 2, 6, 4)
                    include_explanation = st.checkbox("💡 Tạo giải thích", value=True)
                with col2:
                    language = st.selectbox("🌐 Ngôn ngữ:", ["vi", "en"], 
                                          format_func=lambda x: {"vi": "🇻🇳 Tiếng Việt", "en": "🇺🇸 English"}[x])
                    question_types = st.multiselect(
                        "📋 Loại câu hỏi:",
                        ["Lý thuyết", "Tính toán", "Phân tích", "Ứng dụng"],
                        default=["Lý thuyết", "Tính toán"]
                    )

            submitted = st.form_submit_button("🚀 Tạo Đề Thi", type="primary", use_container_width=True)

            if submitted and title and topic:
                self._create_ai_exam(user, title, topic, num_questions, difficulty, description, answer_count, include_explanation, language)

    def _render_manual_creation(self, user: Dict[str, Any], is_mobile: bool):
        """Manual exam creation with mobile support"""
        st.subheader("✍️ Tạo Đề Thi Thủ Công")

        # Initialize session state
        if "manual_exam" not in st.session_state:
            st.session_state.manual_exam = {"title": "", "description": "", "questions": []}

        manual_exam = st.session_state.manual_exam

        # Basic info form
        self._render_manual_exam_info(manual_exam, is_mobile)

        # Add questions
        if manual_exam["title"]:
            st.markdown("### ❓ Thêm câu hỏi")
            self._render_manual_question_form(is_mobile)

            # Show existing questions
            if manual_exam["questions"]:
                self._render_manual_questions_list(manual_exam["questions"])

            # Create exam button
            if len(manual_exam["questions"]) >= 5:
                if st.button("🎯 Hoàn thành đề thi", type="primary", use_container_width=True):
                    self._create_manual_exam(user, manual_exam)
            else:
                st.info(f"📝 Cần thêm {5 - len(manual_exam['questions'])} câu hỏi nữa")

    def _render_manual_exam_info(self, manual_exam: Dict, is_mobile: bool):
        """Render manual exam basic info form"""
        with st.form("exam_info"):
            st.markdown("### 📋 Thông tin đề thi")

            if is_mobile:
                title = st.text_input("📚 Tiêu đề:", value=manual_exam["title"])
                description = st.text_area("📝 Mô tả:", value=manual_exam["description"], height=80)
            else:
                col1, col2 = st.columns(2)
                with col1:
                    title = st.text_input("📚 Tiêu đề:", value=manual_exam["title"])
                with col2:
                    description = st.text_area("📝 Mô tả:", value=manual_exam["description"])

            if st.form_submit_button("💾 Lưu thông tin"):
                st.session_state.manual_exam.update({"title": title, "description": description})
                st.success("✅ Đã lưu thông tin")

    def _render_manual_question_form(self, is_mobile: bool):
        """Manual question input form"""
        with st.form("add_question"):
            question_text = st.text_area("Câu hỏi:", height=100)

            st.write("**Đáp án:**")
            if is_mobile:
                # Mobile: vertical layout
                options = []
                for i in range(4):
                    option = st.text_input(f"Đáp án {chr(65+i)}:", key=f"option_{i}")
                    options.append(option)
            else:
                # Desktop: 2x2 grid
                col1, col2 = st.columns(2)
                options = []
                with col1:
                    options.append(st.text_input("Đáp án A:", key="option_0"))
                    options.append(st.text_input("Đáp án C:", key="option_2"))
                with col2:
                    options.append(st.text_input("Đáp án B:", key="option_1"))
                    options.append(st.text_input("Đáp án D:", key="option_3"))
                options = [options[0], options[1], options[2], options[3]]  # Reorder A,B,C,D

            correct_answer = st.selectbox(
                "Đáp án đúng:",
                options=[0, 1, 2, 3],
                format_func=lambda x: f"{chr(65+x)} - {options[x]}" if options[x] else f"Đáp án {chr(65+x)}"
            )

            explanation = st.text_area("Giải thích (tùy chọn):", height=60)

            if st.form_submit_button("➕ Thêm câu hỏi"):
                if question_text and all(options):
                    question = {
                        "question": question_text,
                        "options": options,
                        "correct": correct_answer,
                        "explanation": explanation if explanation else None
                    }
                    st.session_state.manual_exam["questions"].append(question)
                    st.success("✅ Đã thêm câu hỏi")
                    st.rerun()
                else:
                    st.error("❌ Vui lòng điền đầy đủ thông tin")

    def _render_manual_questions_list(self, questions: List[Dict]):
        """Render list of manual questions"""
        st.markdown(f"### 📝 Danh sách câu hỏi ({len(questions)} câu)")

        for i, q in enumerate(questions):
            with st.expander(f"Câu {i+1}: {q['question'][:50]}..."):
                st.write(f"**{q['question']}**")

                for j, option in enumerate(q["options"]):
                    marker = "✅" if j == q["correct"] else "⭕"
                    st.write(f"{marker} {chr(65+j)}) {option}")

                if q.get("explanation"):
                    st.info(f"💡 {q['explanation']}")

                if st.button(f"🗑️ Xóa", key=f"delete_q_{i}"):
                    st.session_state.manual_exam["questions"].pop(i)
                    st.rerun()

    def _create_ai_exam(self, user: Dict[str, Any], title: str, topic: str, num_questions: int, 
                       difficulty: str, description: str, answer_count: int = 4, 
                       include_explanation: bool = True, language: str = "vi"):
        """Create AI-generated exam"""
        with st.spinner("🤖 AI đang tạo đề thi..."):
            questions = self.ai.generate_questions(
                topic=topic,
                num_questions=num_questions,
                difficulty=difficulty,
                answer_count=answer_count,
                include_explanation=include_explanation
            )

            if questions:
                # Adjust for language
                for q in questions:
                    q["language"] = language

                st.success(f"✅ Đã tạo đề thi với {len(questions)} câu hỏi!")
                st.balloons()

                # Show preview
                self._show_exam_preview(questions, title, "AI", user)
            else:
                st.error("❌ Không thể tạo đề thi")

    def _create_manual_exam(self, user: Dict[str, Any], manual_exam: Dict):
        """Create manually created exam"""
        exam_data = {
            "title": manual_exam["title"],
            "description": manual_exam["description"],
            "questions": manual_exam["questions"],
            "created_by": user["username"],
            "source": "Manual"
        }

        exam_id = db.create_exam(exam_data)

        # Clear manual exam state
        st.session_state.manual_exam = {"title": "", "description": "", "questions": []}

        st.success("✅ Đã tạo đề thi thành công!")
        st.balloons()

        if st.button("📚 Xem đề thi", key="view_manual_exam"):
            st.session_state.current_page = "📚 Bài Thi"
            st.rerun()

    def render_results(self, user: Dict[str, Any]):
        """Enhanced results page with analytics"""
        st.title("📊 Kết Quả Học Tập")

        is_mobile = self._is_mobile_device()

        user_results = db.get_user_results(user["username"])

        if not user_results:
            st.info("📭 Bạn chưa làm bài thi nào.")
            if st.button("📚 Bắt đầu làm bài thi", key="start_first_exam", use_container_width=True):
                st.session_state.current_page = "📚 Bài Thi"
                st.rerun()
            return

        # Enhanced statistics overview
        stats = db.get_analytics(user["username"])
        self._render_results_overview(stats, is_mobile)

        # Performance trends
        if stats["recent_scores"]:
            self._render_performance_chart(stats["recent_scores"], is_mobile)

        # ML insights for results
        if self.ml:
            self._render_results_ml_insights(user["username"], is_mobile)

        # Results table
        self._render_results_table(user_results, is_mobile)

    def _render_results_overview(self, stats: Dict, is_mobile: bool):
        """Render results overview with enhanced metrics"""
        if is_mobile:
            # Mobile: 2x2 grid
            col1, col2 = st.columns(2)
            with col1:
                render_mobile_metric("🎯 Tổng bài thi", str(stats["total_attempts"]))
                render_mobile_metric("🏆 Điểm cao nhất", f"{stats['best_score']:.1f}%")
            with col2:
                render_mobile_metric("📊 Điểm TB", f"{stats['avg_score']:.1f}%")
                render_mobile_metric("✅ Tỷ lệ đậu", f"{stats['pass_rate']:.1f}%")
        else:
            # Desktop: 4-column layout
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("🎯 Tổng bài thi", stats["total_attempts"])
            with col2:
                st.metric("📊 Điểm trung bình", f"{stats['avg_score']:.1f}%")
            with col3:
                st.metric("🏆 Điểm cao nhất", f"{stats['best_score']:.1f}%")
            with col4:
                st.metric("✅ Tỷ lệ đậu", f"{stats['pass_rate']:.1f}%")

        # Additional insights
        if stats.get("difficulty_performance"):
            with st.expander("📈 Hiệu suất theo độ khó", expanded=not is_mobile):
                for difficulty, perf in stats["difficulty_performance"].items():
                    if perf["attempts"] > 0:
                        col1, col2 = st.columns(2)
                        with col1:
                            difficulty_emoji = {"easy": "🟢", "medium": "🟡", "hard": "🔴"}
                            st.write(f"{difficulty_emoji.get(difficulty, '⚪')} **{difficulty.title()}:**")
                        with col2:
                            st.write(f"{perf['avg_score']:.1f}% ({perf['attempts']} bài)")

    def _render_results_ml_insights(self, username: str, is_mobile: bool):
        """Render ML insights for results"""
        with st.expander("🤖 Phân Tích Thông Minh", expanded=not is_mobile):
            try:
                # Learning path recommendations
                learning_path = self.ml.get_learning_path(username)
                if learning_path:
                    st.write("📚 **Lộ trình học tập được đề xuất:**")
                    for i, step in enumerate(learning_path, 1):
                        difficulty_emoji = {"easy": "🟢", "medium": "🟡", "hard": "🔴"}
                        st.write(f"{i}. {difficulty_emoji.get(step['difficulty'], '⚪')} "
                                f"**{step['difficulty'].title()}:** {step['reason']}")

                # User clustering info
                clusters = self.ml.get_user_clusters()
                if clusters.get("user_clusters"):
                    user_cluster_info = next(
                        (c for c in clusters["user_clusters"] if c["username"] == username), None
                    )
                    if user_cluster_info and clusters.get("clusters"):
                        cluster_id = user_cluster_info["cluster"]
                        if cluster_id < len(clusters["clusters"]):
                            cluster = clusters["clusters"][cluster_id]
                            st.info(f"👥 **Nhóm học tập:** {cluster['name']} - {cluster['characteristics']}")

            except Exception as e:
                st.info("🤖 Phân tích thông minh đang tải...")
                logging.error(f"Results ML insights error: {e}")

    def _render_results_table(self, user_results: List[Dict], is_mobile: bool):
        """Render results table with pagination"""
        st.subheader("📋 Lịch Sử Thi Chi Tiết")

        # Pagination
        page_size = 10 if not is_mobile else 5
        total_pages = (len(user_results) + page_size - 1) // page_size

        if total_pages > 1:
            page = st.selectbox("📄 Trang:", range(1, total_pages + 1)) - 1
            start_idx = page * page_size
            end_idx = start_idx + page_size
            display_results = user_results[start_idx:end_idx]
        else:
            display_results = user_results

        # Display results
        for i, result in enumerate(reversed(display_results)):  # Show newest first
            with st.container():
                exam = db.get_exam(result["exam_id"])
                exam_title = exam["title"] if exam else "Đề thi đã xóa"

                created_at = datetime.fromisoformat(result["created_at"])
                score_color = "🟢" if result["score"] >= 60 else "🔴"
                grade = get_grade_text(result["score"])

                if is_mobile:
                    # Mobile: vertical layout
                    st.markdown(f"""
                    **📚 {exam_title}**
                    {score_color} **{result['score']:.1f}%** ({result['correct']}/{result['total']})
                    {grade}
                    📅 {created_at.strftime("%d/%m/%Y %H:%M")}
                    """)

                    if st.button("👁️ Chi tiết", key=f"mobile_result_detail_{result['id']}", use_container_width=True):
                        self._show_result_details(result)
                else:
                    # Desktop: horizontal layout
                    col1, col2, col3, col4, col5 = st.columns([3, 1, 1, 2, 1])

                    with col1:
                        st.write(f"📚 **{exam_title}**")
                    with col2:
                        st.write(f"{score_color} **{result['score']:.1f}%**")
                    with col3:
                        st.write(f"{result['correct']}/{result['total']}")
                    with col4:
                        st.write(f"{created_at.strftime('%d/%m/%Y %H:%M')}")
                        st.caption(f"{grade}")
                    with col5:
                        if st.button("👁️", key=f"desktop_result_detail_{result['id']}", help="Xem chi tiết"):
                            self._show_result_details(result)

                st.markdown("---")

        # Export options
        st.markdown("### 📤 Xuất Báo Cáo")
        if st.button("📄 Xuất báo cáo PDF", key="export_results_pdf", use_container_width=is_mobile):
            self._export_results_report(user_results)

    def _show_result_details(self, result: Dict):
        """Show detailed result analysis"""
        with st.expander(f"📊 Chi tiết kết quả (ID: {result['id']})", expanded=True):
            exam = db.get_exam(result["exam_id"])

            # Summary
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("📊 Điểm số", f"{result['score']:.1f}%")

            with col2:
                st.metric("✅ Đúng/Tổng", f"{result['correct']}/{result['total']}")

            with col3:
                created_at = datetime.fromisoformat(result["created_at"])
                st.write(f"**📅 Ngày thi:** {created_at.strftime('%d/%m/%Y %H:%M')}")

            # Time taken if available
            if result.get("time_taken"):
                st.info(f"⏱️ **Thời gian làm bài:** {format_time(result['time_taken'])}")

            # Question by question analysis (if stored)
            if exam and exam.get("questions") and result.get("answers"):
                st.subheader("📝 Phân tích từng câu")

                questions = exam["questions"]
                answers = result["answers"]

                for i, q in enumerate(questions):
                    user_answer = answers.get(str(i))
                    if user_answer is None:
                        continue

                    correct_answer = q["correct"]
                    is_correct = user_answer == correct_answer

                    # Question header
                    status_icon = "✅" if is_correct else "❌"
                    difficulty_emoji = {"easy": "🟢", "medium": "🟡", "hard": "🔴"}
                    difficulty = q.get("difficulty", "medium")

                    st.write(f"{status_icon} {difficulty_emoji.get(difficulty, '⚪')} **Câu {i+1}:** {q['question']}")

                    # Show options
                    for j, option in enumerate(q["options"]):
                        if j == correct_answer and j == user_answer:
                            st.success(f"   ✅ {chr(65+j)}) {option} *(Đáp án đúng - Bạn đã chọn)*")
                        elif j == correct_answer:
                            st.info(f"   ✅ {chr(65+j)}) {option} *(Đáp án đúng)*")
                        elif j == user_answer:
                            st.error(f"   ❌ {chr(65+j)}) {option} *(Bạn đã chọn)*")
                        else:
                            st.write(f"   ⭕ {chr(65+j)}) {option}")

                    # Show explanation if available
                    if q.get("explanation"):
                        st.info(f"💡 **Giải thích:** {q['explanation']}")

                    st.write("")

    def _export_results_report(self, results: List[Dict]):
        """Export results report"""
        try:
            st.info("📄 Tính năng xuất báo cáo đang được phát triển...")
            # In a real implementation, you would generate a PDF report here

        except Exception as e:
            st.error(f"❌ Lỗi xuất báo cáo: {e}")
