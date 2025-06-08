"""
Authentication and user management system
"""

import streamlit as st
import hashlib
import secrets
from typing import Optional, Dict, Any
from datetime import datetime
import logging
from database import db

class AuthSystem:
    """User authentication and session management"""
    
    def __init__(self):
        """Initialize authentication system"""
        self._ensure_demo_user()
    
    def _ensure_demo_user(self):
        """Ensure demo user exists"""
        if not db.get_user("demo"):
            demo_data = {
                "password": self._hash_password("demo123"),
                "name": "Demo User",
                "role": "student",
                "email": "demo@example.com"
            }
            db.create_user("demo", demo_data)
            logging.info("Demo user created")
    
    def _hash_password(self, password: str) -> str:
        """Hash password with salt"""
        salt = secrets.token_hex(16)
        hashed = hashlib.sha256(f"{salt}{password}".encode()).hexdigest()
        return f"{salt}:{hashed}"
    
    def _verify_password(self, password: str, hashed: str) -> bool:
        """Verify password against hash"""
        try:
            if ':' not in hashed:
                # Legacy support for simple hash
                return hashlib.sha256(password.encode()).hexdigest() == hashed
            
            salt, hash_part = hashed.split(':', 1)
            expected = hashlib.sha256(f"{salt}{password}".encode()).hexdigest()
            return secrets.compare_digest(hash_part, expected)
        except Exception:
            return False
    
    def login(self, username: str, password: str) -> bool:
        """Authenticate user and create session"""
        user = db.get_user(username)
        if user and self._verify_password(password, user["password"]):
            # Update last login
            db.update_user(username, {"last_login": datetime.now().isoformat()})
            
            # Create session
            session_data = {
                "username": username,
                "name": user["name"],
                "role": user["role"],
                "email": user.get("email", ""),
                "login_time": datetime.now().isoformat()
            }
            st.session_state.user = session_data
            st.session_state.authenticated = True
            
            logging.info(f"User {username} logged in")
            return True
        
        logging.warning(f"Failed login attempt for {username}")
        return False
    
    def register(self, username: str, password: str, name: str, email: str = "") -> tuple[bool, str]:
        """Register new user"""
        # Validation
        if len(username) < 3:
            return False, "Username phải có ít nhất 3 ký tự"
        
        if len(password) < 6:
            return False, "Mật khẩu phải có ít nhất 6 ký tự"
        
        if not name.strip():
            return False, "Họ tên không được trống"
        
        # Check if user exists
        if db.get_user(username):
            return False, "Username đã tồn tại"
        
        # Create user
        user_data = {
            "password": self._hash_password(password),
            "name": name.strip(),
            "role": "student",
            "email": email.strip()
        }
        
        if db.create_user(username, user_data):
            logging.info(f"New user registered: {username}")
            return True, "Đăng ký thành công"
        else:
            return False, "Lỗi tạo tài khoản"
    
    def get_current_user(self) -> Optional[Dict]:
        """Get current authenticated user"""
        if st.session_state.get("authenticated") and "user" in st.session_state:
            return st.session_state.user
        return None
    
    def logout(self):
        """Logout current user"""
        user = self.get_current_user()
        if user:
            logging.info(f"User {user['username']} logged out")
        
        # Clear session
        for key in ["user", "authenticated", "current_page", "exam_taking"]:
            if key in st.session_state:
                del st.session_state[key]
    
    def update_profile(self, username: str, updates: Dict) -> tuple[bool, str]:
        """Update user profile"""
        try:
            # Validate updates
            if "name" in updates and not updates["name"].strip():
                return False, "Họ tên không được trống"
            
            # Update database
            db.update_user(username, updates)
            
            # Update session if current user
            current_user = self.get_current_user()
            if current_user and current_user["username"] == username:
                st.session_state.user.update(updates)
            
            return True, "Cập nhật thành công"
        
        except Exception as e:
            logging.error(f"Profile update error: {e}")
            return False, "Lỗi cập nhật profile"
    
    def change_password(self, username: str, old_password: str, new_password: str) -> tuple[bool, str]:
        """Change user password"""
        user = db.get_user(username)
        if not user:
            return False, "Người dùng không tồn tại"
        
        if not self._verify_password(old_password, user["password"]):
            return False, "Mật khẩu cũ không đúng"
        
        if len(new_password) < 6:
            return False, "Mật khẩu mới phải có ít nhất 6 ký tự"
        
        # Update password
        updates = {"password": self._hash_password(new_password)}
        db.update_user(username, updates)
        
        logging.info(f"Password changed for user {username}")
        return True, "Đổi mật khẩu thành công"
    
    def render_login(self):
        """Render login/register interface"""
        st.title("🔐 Đăng Nhập Hệ Thống")
        
        # Hero section
        st.markdown("""
        <div style="text-align: center; padding: 40px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    color: white; border-radius: 15px; margin: 30px 0;">
            <h1>🚀 Exam Generator Pro</h1>
            <h3>Hệ thống thi trắc nghiệm thông minh</h3>
            <p>Tạo đề thi bằng AI • Luyện tập cá nhân hóa • Phân tích kết quả chi tiết</p>
        </div>
        """, unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["🚀 Đăng Nhập", "📝 Đăng Ký"])
        
        with tab1:
            self._render_login_form()
        
        with tab2:
            self._render_register_form()
    
    def _render_login_form(self):
        """Render login form"""
        with st.form("login_form"):
            st.subheader("Đăng Nhập")
            
            username = st.text_input("👤 Username:", placeholder="Nhập username...")
            password = st.text_input("🔑 Password:", type="password", placeholder="Nhập password...")
            
            col1, col2 = st.columns(2)
            
            with col1:
                login_btn = st.form_submit_button("🚀 Đăng Nhập", type="primary", use_container_width=True)
            
            with col2:
                demo_btn = st.form_submit_button("👤 Demo Account", use_container_width=True)
            
            if login_btn:
                if not username or not password:
                    st.error("❌ Vui lòng nhập đầy đủ thông tin")
                elif self.login(username, password):
                    st.success(f"✅ Chào mừng trở lại!")
                    st.rerun()
                else:
                    st.error("❌ Thông tin đăng nhập không đúng")
            
            if demo_btn:
                if self.login("demo", "demo123"):
                    st.success("✅ Đã đăng nhập bằng tài khoản demo!")
                    st.rerun()
                else:
                    st.error("❌ Lỗi đăng nhập demo")
        
        # Help text
        st.info("💡 **Tài khoản demo:** Username: `demo` | Password: `demo123`")
    
    def _render_register_form(self):
        """Render registration form"""
        with st.form("register_form"):
            st.subheader("Đăng Ký Tài Khoản Mới")
            
            col1, col2 = st.columns(2)
            
            with col1:
                username = st.text_input("👤 Username:", placeholder="Tối thiểu 3 ký tự")
                name = st.text_input("📝 Họ và tên:", placeholder="Nhập họ tên đầy đủ")
            
            with col2:
                email = st.text_input("📧 Email:", placeholder="email@example.com (tùy chọn)")
                password = st.text_input("🔑 Password:", type="password", placeholder="Tối thiểu 6 ký tự")
            
            confirm_password = st.text_input("🔑 Xác nhận Password:", type="password")
            
            register_btn = st.form_submit_button("📝 Đăng Ký", type="primary", use_container_width=True)
            
            if register_btn:
                if not all([username, name, password, confirm_password]):
                    st.error("❌ Vui lòng điền đầy đủ thông tin bắt buộc")
                elif password != confirm_password:
                    st.error("❌ Mật khẩu xác nhận không khớp")
                else:
                    success, message = self.register(username, password, name, email)
                    if success:
                        st.success(f"✅ {message}")
                        st.info("👉 Chuyển sang tab **Đăng Nhập** để vào hệ thống")
                    else:
                        st.error(f"❌ {message}")
    
    def render_profile(self, user: Dict):
        """Render user profile page"""
        st.title("👤 Thông Tin Cá Nhân")
        
        tab1, tab2 = st.tabs(["📝 Profile", "🔑 Đổi Mật Khẩu"])
        
        with tab1:
            self._render_profile_tab(user)
        
        with tab2:
            self._render_password_tab(user)
    
    def _render_profile_tab(self, user: Dict):
        """Render profile information tab"""
        col1, col2 = st.columns([2, 1])
        
        with col1:
            with st.form("profile_form"):
                st.subheader("Thông Tin Cá Nhân")
                
                new_name = st.text_input("📝 Họ và tên:", value=user["name"])
                new_email = st.text_input("📧 Email:", value=user.get("email", ""))
                
                if st.form_submit_button("💾 Cập Nhật", type="primary"):
                    success, message = self.update_profile(user["username"], {
                        "name": new_name,
                        "email": new_email
                    })
                    if success:
                        st.success(f"✅ {message}")
                        st.rerun()
                    else:
                        st.error(f"❌ {message}")
        
        with col2:
            st.subheader("Thống Kê")
            user_data = db.get_user(user["username"])
            
            if user_data:
                st.info(f"**Username:** {user['username']}")
                st.info(f"**Vai trò:** {user['role'].title()}")
                
                if user_data.get("created_at"):
                    created = datetime.fromisoformat(user_data["created_at"])
                    st.info(f"**Tham gia:** {created.strftime('%d/%m/%Y')}")
                
                if user_data.get("last_login"):
                    last_login = datetime.fromisoformat(user_data["last_login"])
                    st.info(f"**Đăng nhập cuối:** {last_login.strftime('%d/%m/%Y %H:%M')}")
    
    def _render_password_tab(self, user: Dict):
        """Render password change tab"""
        with st.form("password_form"):
            st.subheader("Đổi Mật Khẩu")
            
            old_password = st.text_input("🔑 Mật khẩu hiện tại:", type="password")
            new_password = st.text_input("🔑 Mật khẩu mới:", type="password")
            confirm_password = st.text_input("🔑 Xác nhận mật khẩu mới:", type="password")
            
            if st.form_submit_button("🔐 Đổi Mật Khẩu", type="primary"):
                if not all([old_password, new_password, confirm_password]):
                    st.error("❌ Vui lòng điền đầy đủ thông tin")
                elif new_password != confirm_password:
                    st.error("❌ Mật khẩu mới không khớp")
                else:
                    success, message = self.change_password(user["username"], old_password, new_password)
                    if success:
                        st.success(f"✅ {message}")
                    else:
                        st.error(f"❌ {message}")
        
        # Logout button
        st.markdown("---")
        if st.button("🚪 Đăng Xuất", use_container_width=True):
            self.logout()
            st.rerun()

    def _ensure_demo_user(self):
        """Ensure demo user and admin user exist"""
        # Create demo user
        if not db.get_user("demo"):
            demo_data = {
                "password": self._hash_password("demo123"),
                "name": "Demo User",
                "role": "student",
                "email": "demo@example.com"
            }
            db.create_user("demo", demo_data)
            logging.info("Demo user created")
        
        # Create admin user
        if not db.get_user("admin"):
            admin_data = {
                "password": self._hash_password("admin123"),
                "name": "Administrator",
                "role": "admin",
                "email": "admin@example.com"
            }
            db.create_user("admin", admin_data)
            logging.info("Admin user created")

