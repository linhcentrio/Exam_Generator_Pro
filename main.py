""" Exam Generator Pro v2.0 - Enhanced Main Application """

import streamlit as st
import logging
from typing import Dict, Any
from pathlib import Path

# Create logs directory
Path("logs").mkdir(exist_ok=True)

# Enhanced logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)

# Import enhanced components
from auth import AuthSystem
from exam_system import ExamSystem
from ai_generator import get_ai_generator
from utils import setup_page_config, initialize_session_state, get_system_health
from ml_analytics import get_ml_analytics
from rag_system import get_rag_system

class ExamApp:
    """Enhanced main application with ML and RAG support"""

    def __init__(self):
        """Initialize enhanced application components"""
        self.auth = AuthSystem()
        self.ai = get_ai_generator()
        self.ml = get_ml_analytics()
        self.rag = get_rag_system()
        self.exam = ExamSystem(self.ai)

        # Initialize system health monitoring
        self.health_status = get_system_health()

    def run(self):
        """Enhanced application runner"""
        try:
            # Initialize session state
            initialize_session_state()

            # Check authentication
            user = self.auth.get_current_user()
            if not user:
                self.auth.render_login()
                return

            # Render enhanced navigation
            self._render_enhanced_navigation(user)

            # Handle exam taking state - NO RECOVERY OPTIONS
            if st.session_state.get("exam_taking"):
                self._render_exam_taking_only(user)
                return

            # Route to selected page
            page = st.session_state.get("current_page", "🏠 Dashboard")
            self._route_page(page, user)

        except Exception as e:
            self._handle_critical_error(e)

    def _render_exam_taking_only(self, user: Dict[str, Any]):
        """Render exam taking without recovery options"""
        try:
            self.exam.render_taking_exam(user)
        except Exception as e:
            st.error("❌ Lỗi khi làm bài thi")
            st.exception(e)
            
            # Simple recovery for exam
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔄 Thử lại", key="exam_retry"):
                    st.rerun()
            with col2:
                if st.button("🏠 Về Dashboard", key="exam_home"):
                    # Clear exam state
                    exam_keys = ["exam_taking", "current_exam_id", "exam_questions", 
                               "user_answers", "current_question", "exam_start_time"]
                    for key in exam_keys:
                        if key in st.session_state:
                            del st.session_state[key]
                    st.session_state.current_page = "🏠 Dashboard"
                    st.rerun()

    def _render_enhanced_navigation(self, user: Dict[str, Any]):
        """Enhanced sidebar navigation with admin support"""
        with st.sidebar:
            # User profile section
            self._render_user_profile_section(user)

            # Navigation menu với admin support
            self._render_navigation_menu(user)

            # System status
            self._render_system_status()

            # Quick stats
            self._render_quick_stats(user)

            # Logout section
            self._render_logout_section()

    def _render_user_profile_section(self, user: Dict[str, Any]):
        """Enhanced user profile section"""
        # Detect mobile mode
        is_mobile = st.session_state.get('mobile_mode', False)
        
        # Admin badge
        admin_badge = "👑 ADMIN" if user.get('role') == 'admin' else user['role'].title()

        profile_html = f"""
        <div style="
            text-align: center;
            padding: {'15px' if is_mobile else '20px'};
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        ">
            <div style="font-size: {'24px' if not is_mobile else '20px'};">👋</div>
            <h3 style="margin: 10px 0; font-size: {'18px' if not is_mobile else '16px'};">{user['name']}</h3>
            <p style="margin: 0; opacity: 0.9; font-size: {'14px' if not is_mobile else '12px'};">
                <strong>{admin_badge}</strong>
            </p>
        </div>
        """
        st.markdown(profile_html, unsafe_allow_html=True)

    def _render_navigation_menu(self, user: Dict[str, Any]):
        """Enhanced navigation menu với admin panel"""
        st.markdown("### 🧭 Navigation")

        # Standard pages
        pages = [
            ("🏠 Dashboard", "Dashboard chính"),
            ("📚 Bài Thi", "Danh sách bài thi"),
            ("📝 Tạo Đề", "Tạo đề thi mới"),
            ("📊 Kết Quả", "Xem kết quả"),
            ("👤 Profile", "Thông tin cá nhân")
        ]
        
        # Add admin page if user is admin
        if user.get('role') == 'admin':
            pages.append(("👑 Admin", "Quản trị hệ thống"))

        current_page = st.session_state.get("current_page", "🏠 Dashboard")

        for page_name, description in pages:
            is_current = current_page == page_name

            # Enhanced button styling
            button_style = "primary" if is_current else "secondary"

            if st.button(
                page_name,
                key=f"nav_{page_name}",
                use_container_width=True,
                type=button_style,
                help=description
            ):
                st.session_state.current_page = page_name
                st.rerun()

    def _render_system_status(self):
        """Render system status indicators"""
        st.markdown("---")
        st.markdown("### ⚡ System Status")

        # AI Generator status
        ai_status = "🟢 Online" if self.ai.is_available() else "🔴 Offline"
        st.caption(f"🤖 AI: {ai_status}")

        # RAG System status
        rag_status = "🟢 Online" if self.rag.is_available() else "🔴 Offline"
        st.caption(f"📚 RAG: {rag_status}")

        # Database status
        st.caption("💾 DB: 🟢 Online")

        # Performance indicator
        cache_size = len(st.session_state)
        if cache_size > 50:
            st.caption("⚠️ High cache usage")
        else:
            st.caption("✅ Performance OK")

    def _render_quick_stats(self, user: Dict[str, Any]):
        """Render quick user statistics"""
        st.markdown("---")
        st.markdown("### 📊 Quick Stats")

        try:
            # Get cached stats
            from utils import cached_user_stats
            stats = cached_user_stats(user["username"])

            st.metric("📝 Attempts", stats.get("total_attempts", 0))
            st.metric("📊 Avg Score", f"{stats.get('avg_score', 0):.1f}%")

            # Trend indicator
            trend = stats.get("score_trend", "stable")
            trend_emoji = {"improving": "📈", "declining": "📉", "stable": "➡️"}
            st.caption(f"Trend: {trend_emoji.get(trend, '➡️')} {trend}")

        except Exception as e:
            st.caption("Stats loading...")
            logging.error(f"Quick stats error: {e}")

    def _render_logout_section(self):
        """Render logout section"""
        st.markdown("---")

        # Clear cache button
        if st.button("🗑️ Clear Cache", use_container_width=True, help="Clear application cache"):
            st.cache_data.clear()
            st.cache_resource.clear()
            st.success("Cache cleared!")
            st.rerun()

        # Logout button
        if st.button("🚪 Logout", use_container_width=True, type="primary"):
            self.auth.logout()
            st.rerun()

    def _route_page(self, page: str, user: Dict[str, Any]):
        """Enhanced page routing with error handling"""
        try:
            # Performance monitoring
            from utils import get_performance_monitor
            monitor = get_performance_monitor()
            monitor.checkpoint(f"page_load_{page}")

            # Route to appropriate page
            if page == "🏠 Dashboard":
                self.exam.render_dashboard(user)
            elif page == "📚 Bài Thi":
                self.exam.render_exams(user)
            elif page == "📝 Tạo Đề":
                self.exam.render_create_exam(user)
            elif page == "📊 Kết Quả":
                self.exam.render_results(user)
            elif page == "👤 Profile":
                self.auth.render_profile(user)
            elif page == "👑 Admin":
                if user.get('role') == 'admin':
                    self._render_admin_panel(user)
                else:
                    st.error("❌ Không có quyền truy cập")
            else:
                st.error("❌ Page not found")
                logging.warning(f"Unknown page requested: {page}")

            monitor.checkpoint(f"page_render_{page}")

            # Show performance info in development (admin only)
            if st.session_state.get("show_performance", False) and user.get('role') == 'admin':
                with st.expander("⚡ Performance Info"):
                    perf_report = monitor.get_report()
                    st.json(perf_report)

        except Exception as e:
            self._handle_page_error(page, e)

    def _render_admin_panel(self, user: Dict[str, Any]):
        """Render admin panel"""
        st.title("👑 Admin Panel")
        
        if user.get('role') != 'admin':
            st.error("❌ Unauthorized access")
            return

        # Admin tabs
        admin_tabs = st.tabs(["📊 System Overview", "👥 Users", "🗄️ Database", "⚙️ Settings"])
        
        with admin_tabs[0]:  # System Overview
            self._render_system_overview()
            
        with admin_tabs[1]:  # Users Management
            self._render_users_management()
            
        with admin_tabs[2]:  # Database Management
            self._render_database_management()
            
        with admin_tabs[3]:  # Settings
            self._render_admin_settings()

    def _render_system_overview(self):
        """Render system overview for admin"""
        st.subheader("📊 System Overview")
        
        # System Health
        health = get_system_health()
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("💾 Database", "✅ Healthy" if health.get("database") else "❌ Error")
        with col2:
            st.metric("🤖 AI Generator", health.get("ai_generator", "❌ Unavailable"))
        with col3:
            st.metric("📚 RAG System", health.get("rag_system", "❌ Unavailable"))
        with col4:
            st.metric("📊 Cache Size", health.get("cache_size", 0))

        # System Stats
        from utils import get_cached_system_stats
        stats = get_cached_system_stats()
        
        st.subheader("📈 System Statistics")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("👥 Total Users", stats.get("total_users", 0))
        with col2:
            st.metric("📝 Total Exams", stats.get("total_exams", 0))
        with col3:
            st.metric("📊 Total Attempts", stats.get("total_attempts", 0))
        with col4:
            st.metric("🔥 Recent Activity", stats.get("recent_activity", 0))

        # Recovery Options (Only for Admin)
        st.subheader("🔧 Recovery Options")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🔄 Reload App", use_container_width=True):
                st.rerun()
        
        with col2:
            if st.button("🗑️ Clear All Cache", use_container_width=True):
                st.cache_data.clear()
                st.cache_resource.clear()
                st.success("✅ Cache cleared")
                st.rerun()
        
        with col3:
            if st.button("🔄 Reset Session", use_container_width=True):
                # Keep authentication but clear other states
                auth_keys = ["authenticated", "user"]
                auth_data = {k: st.session_state.get(k) for k in auth_keys}
                st.session_state.clear()
                st.session_state.update(auth_data)
                st.success("✅ Session reset")
                st.rerun()

    def _render_users_management(self):
        """Render users management"""
        st.subheader("👥 Users Management")
        
        try:
            from database import db
            
            # Get all users (admin only)
            with db.get_connection() as conn:
                users = conn.execute("SELECT username, name, role, created_at, last_login FROM users").fetchall()
            
            if users:
                st.write(f"**Total Users: {len(users)}**")
                
                for user_row in users:
                    with st.expander(f"👤 {user_row['name']} (@{user_row['username']})"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write(f"**Role:** {user_row['role']}")
                            st.write(f"**Created:** {user_row['created_at'][:10] if user_row['created_at'] else 'Unknown'}")
                        
                        with col2:
                            st.write(f"**Last Login:** {user_row['last_login'][:10] if user_row['last_login'] else 'Never'}")
                            
                            # Role management
                            new_role = st.selectbox(
                                "Change Role:",
                                ["student", "teacher", "admin"],
                                index=["student", "teacher", "admin"].index(user_row['role']),
                                key=f"role_{user_row['username']}"
                            )
                            
                            if st.button(f"Update Role", key=f"update_{user_row['username']}"):
                                db.update_user(user_row['username'], {"role": new_role})
                                st.success(f"✅ Updated {user_row['username']} to {new_role}")
                                st.rerun()
            else:
                st.info("No users found")
                
        except Exception as e:
            st.error(f"❌ Error loading users: {e}")

    def _render_database_management(self):
        """Render database management"""
        st.subheader("🗄️ Database Management")
        
        try:
            from database import db
            
            # Database info
            with db.get_connection() as conn:
                # Get table sizes
                tables = ["users", "exams", "results", "knowledge_base"]
                
                st.write("**Table Statistics:**")
                for table in tables:
                    try:
                        count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                        st.write(f"• **{table}**: {count} records")
                    except:
                        st.write(f"• **{table}**: Table not found")
            
            # Database actions
            st.subheader("🔧 Database Actions")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("🔄 Upgrade Database Schema", use_container_width=True):
                    if db.upgrade_database():
                        st.success("✅ Database upgraded successfully")
                    else:
                        st.error("❌ Database upgrade failed")
            
            with col2:
                if st.button("🗑️ Clear Cache", use_container_width=True):
                    db.clear_cache()
                    st.success("✅ Database cache cleared")
                    
        except Exception as e:
            st.error(f"❌ Database management error: {e}")

    def _render_admin_settings(self):
        """Render admin settings"""
        st.subheader("⚙️ Admin Settings")
        
        # Performance settings
        st.write("**Performance Settings:**")
        
        show_perf = st.checkbox(
            "Show Performance Info",
            value=st.session_state.get("show_performance", False)
        )
        st.session_state.show_performance = show_perf
        
        # Debug mode
        debug_mode = st.checkbox(
            "Debug Mode",
            value=st.session_state.get("debug_mode", False)
        )
        st.session_state.debug_mode = debug_mode
        
        # Maintenance mode
        maintenance_mode = st.checkbox(
            "Maintenance Mode",
            value=st.session_state.get("maintenance_mode", False)
        )
        st.session_state.maintenance_mode = maintenance_mode
        
        if maintenance_mode:
            st.warning("⚠️ Maintenance mode enabled - normal users will see maintenance message")

    def _handle_page_error(self, page: str, error: Exception):
        """Handle page-specific errors"""
        st.error(f"❌ Error loading page: {page}")
        st.exception(error)
        logging.error(f"Page error [{page}]: {error}")

        # Recovery options
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Retry"):
                st.rerun()
        with col2:
            if st.button("🏠 Go Home"):
                st.session_state.current_page = "🏠 Dashboard"
                st.rerun()

    def _handle_critical_error(self, error: Exception):
        """Handle critical application errors"""
        st.error("💥 Critical system error occurred")
        st.exception(error)
        logging.critical(f"Critical error: {error}")

        # Emergency recovery options
        st.markdown("### 🆘 Recovery Options")
        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("🔄 Reload App", use_container_width=True):
                st.rerun()

        with col2:
            if st.button("🗑️ Clear All Cache", use_container_width=True):
                st.cache_data.clear()
                st.cache_resource.clear()
                for key in list(st.session_state.keys()):
                    if key != "authenticated":  # Keep authentication
                        del st.session_state[key]
                st.rerun()

        with col3:
            if st.button("🚪 Force Logout", use_container_width=True):
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.rerun()

        # Show system health
        st.markdown("### 🏥 System Health")
        health = get_system_health()
        st.json(health)

def main():
    """Enhanced application entry point"""
    try:
        # Setup enhanced page configuration
        setup_page_config()

        # Initialize and run enhanced app
        app = ExamApp()
        app.run()

    except Exception as e:
        # Final fallback error handling
        st.error("💥 Fatal application error")
        st.exception(e)
        logging.critical(f"Fatal error: {e}")

        # Minimal recovery interface
        if st.button("🔄 Emergency Restart"):
            st.cache_data.clear()
            st.cache_resource.clear()
            st.session_state.clear()
            st.rerun()

if __name__ == "__main__":
    main()
