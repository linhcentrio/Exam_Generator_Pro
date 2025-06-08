""" Enhanced Utilities with Mobile Support and Performance Optimization """

import streamlit as st
import subprocess
import tempfile
import json
import base64
from pathlib import Path
from typing import List, Dict, Any, Optional, Union, Tuple
from datetime import datetime, timedelta
import logging
import hashlib
import secrets
import time

def setup_page_config():
    """Enhanced page configuration with mobile support"""
    st.set_page_config(
        page_title="Exam Generator Pro",
        page_icon="🚀",
        layout="wide",
        initial_sidebar_state="auto",  # Auto-collapse on mobile
        menu_items={
            'Get Help': 'https://github.com/exam-generator-pro',
            'Report a bug': 'https://github.com/exam-generator-pro/issues',
            'About': """
            # 🚀 Exam Generator Pro v2.0
            
            ## AI-Powered Exam System with RAG & ML Analytics
            
            ✨ **New Features:**
            - 🤖 RAG Question Generation from Documents
            - 📊 ML-Powered Analytics & Predictions
            - 📱 Mobile-Responsive Interface
            - 📚 Knowledge Base Management
            - 🎯 Personalized Recommendations
            
            **© 2025 Exam Generator Pro**
            """
        }
    )
    
    # Inject mobile-responsive CSS
    st.markdown("""
    <style>
    /* Mobile optimizations */
    @media (max-width: 768px) {
        .main > div {
            padding: 1rem 0.5rem;
        }
        
        .stButton > button {
            width: 100%;
            margin: 0.25rem 0;
        }
        
        .stSelectbox > div > div {
            font-size: 14px;
        }
        
        .stMetric {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 1rem;
            border-radius: 10px;
            color: white;
            margin: 0.5rem 0;
        }
        
        .stExpander {
            margin: 0.5rem 0;
        }
    }
    
    /* Touch-friendly buttons */
    .stButton > button {
        min-height: 44px;
        border-radius: 8px;
        font-weight: 500;
    }
    
    /* Enhanced metrics */
    .stMetric {
        transition: transform 0.2s ease;
    }
    
    .stMetric:hover {
        transform: translateY(-2px);
    }
    
    /* Progress bars */
    .stProgress > div > div {
        border-radius: 10px;
    }
    
    /* Sidebar mobile */
    @media (max-width: 768px) {
        .css-1d391kg {
            padding: 0.5rem 1rem;
        }
    }
    </style>
    """, unsafe_allow_html=True)

def initialize_session_state():
    """Enhanced session state initialization"""
    defaults = {
        'authenticated': False,
        'current_page': '🏠 Dashboard',
        'exam_taking': False,
        'shuffle_questions': True,
        'theme': 'light',
        'mobile_mode': detect_mobile_device(),
        'cache_timestamp': time.time(),
        'user_preferences': {},
        'performance_cache': {},
        'last_activity': datetime.now().isoformat()
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def detect_mobile_device() -> bool:
    """Detect mobile device using JavaScript injection"""
    # This is a simplified detection - in production, use proper user agent detection
    mobile_js = """
    <script>
    if (window.innerWidth <= 768) {
        window.parent.postMessage({type: 'mobile_detected'}, '*');
    }
    </script>
    """
    st.components.v1.html(mobile_js, height=0)
    return st.session_state.get('mobile_detected', False)

# Enhanced caching decorators
@st.cache_data(ttl=3600, max_entries=100)
def cached_analytics(username: str) -> Dict[str, Any]:
    """Cached analytics with 1-hour TTL"""
    from database import db
    return db.get_analytics(username)

@st.cache_data(ttl=1800, max_entries=50)
def cached_user_stats(username: str) -> Dict[str, Any]:
    """Cached user statistics"""
    from database import db
    return db.get_analytics(username)

def calculate_score(questions: List[Dict[str, Any]], answers: Dict[Union[str, int], int]) -> Dict[str, Any]:
    """Enhanced score calculation with detailed analytics"""
    if not questions:
        return {"correct": 0, "total": 0, "percentage": 0, "detailed_analysis": {}}

    correct = 0
    total = len(questions)
    difficulty_performance = {"easy": {"correct": 0, "total": 0}, 
                            "medium": {"correct": 0, "total": 0}, 
                            "hard": {"correct": 0, "total": 0}}
    
    question_analysis = []

    for i, question in enumerate(questions):
        user_answer = answers.get(str(i)) or answers.get(i)
        is_correct = user_answer == question["correct"]
        
        if is_correct:
            correct += 1
        
        # Track by difficulty if available
        difficulty = question.get("difficulty", "medium")
        if difficulty in difficulty_performance:
            difficulty_performance[difficulty]["total"] += 1
            if is_correct:
                difficulty_performance[difficulty]["correct"] += 1
        
        question_analysis.append({
            "question_index": i,
            "correct": is_correct,
            "user_answer": user_answer,
            "correct_answer": question["correct"],
            "difficulty": difficulty
        })

    percentage = (correct / total * 100) if total > 0 else 0
    
    # Calculate difficulty percentages
    for diff_data in difficulty_performance.values():
        if diff_data["total"] > 0:
            diff_data["percentage"] = (diff_data["correct"] / diff_data["total"]) * 100
        else:
            diff_data["percentage"] = 0

    return {
        "correct": correct,
        "total": total,
        "percentage": percentage,
        "grade": get_grade_text(percentage),
        "difficulty_performance": difficulty_performance,
        "question_analysis": question_analysis,
        "time_per_question": 0,  # Will be calculated elsewhere
        "completion_rate": (len(answers) / total * 100) if total > 0 else 0
    }

def get_grade_text(percentage: float) -> str:
    """Enhanced grade text with emojis"""
    if percentage >= 95:
        return "🏆 Xuất sắc"
    elif percentage >= 85:
        return "🥇 Giỏi"
    elif percentage >= 75:
        return "🥈 Khá"
    elif percentage >= 60:
        return "🥉 Trung bình"
    elif percentage >= 50:
        return "⚠️ Yếu"
    else:
        return "❌ Kém"

def format_time(seconds: float) -> str:
    """Enhanced time formatting"""
    if seconds < 60:
        return f"{int(seconds)}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        remaining_seconds = int(seconds % 60)
        return f"{minutes}m {remaining_seconds}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h {minutes}m"

def format_datetime(dt_string: str, mobile: bool = False) -> str:
    """Mobile-responsive datetime formatting"""
    try:
        dt = datetime.fromisoformat(dt_string.replace('Z', '+00:00'))
        if mobile:
            return dt.strftime("%d/%m %H:%M")
        else:
            return dt.strftime("%d/%m/%Y %H:%M")
    except:
        return dt_string[:16] if len(dt_string) > 16 else dt_string

# Performance monitoring
class PerformanceMonitor:
    """Simple performance monitoring"""
    
    def __init__(self):
        self.start_time = time.time()
        self.checkpoints = {}
    
    def checkpoint(self, name: str):
        """Add performance checkpoint"""
        self.checkpoints[name] = time.time() - self.start_time
    
    def get_report(self) -> Dict[str, float]:
        """Get performance report"""
        return {
            "total_time": time.time() - self.start_time,
            "checkpoints": self.checkpoints
        }

@st.cache_resource
def get_performance_monitor():
    """Get cached performance monitor"""
    return PerformanceMonitor()

# Enhanced export functions
def export_exam_pdf(exam: Dict[str, Any]) -> Optional[bytes]:
    """Enhanced PDF export with better error handling"""
    try:
        # Try multiple PDF generation methods
        methods = [
            ("weasyprint", _create_pdf_weasyprint),
            ("reportlab", _create_pdf_reportlab),
            ("html", _create_html_fallback)
        ]
        
        for method_name, method_func in methods:
            try:
                logging.info(f"Attempting PDF generation with {method_name}")
                result = method_func(exam)
                if result:
                    logging.info(f"PDF generated successfully with {method_name}")
                    return result
            except ImportError:
                logging.warning(f"{method_name} not available")
                continue
            except Exception as e:
                logging.error(f"{method_name} failed: {e}")
                continue
        
        # Final fallback to plain text
        return create_text_exam(exam).encode('utf-8')
        
    except Exception as e:
        logging.error(f"All PDF generation methods failed: {e}")
        return None

def _create_pdf_weasyprint(exam: Dict[str, Any]) -> bytes:
    """Create PDF using weasyprint"""
    import weasyprint
    html_content = create_html_exam(exam)
    return weasyprint.HTML(string=html_content).write_pdf()

def _create_pdf_reportlab(exam: Dict[str, Any]) -> bytes:
    """Create PDF using reportlab"""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    from reportlab.lib.units import inch
    import io

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=inch, bottomMargin=inch)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('CustomTitle', parent=styles['Title'], 
                                fontSize=18, spaceAfter=30, alignment=1)
    
    content = []
    content.append(Paragraph(exam['title'], title_style))
    content.append(Paragraph(f"<b>Số câu hỏi:</b> {len(exam['questions'])}", styles['Normal']))
    content.append(Spacer(1, 20))
    
    # Add questions
    for i, question in enumerate(exam['questions'], 1):
        content.append(Paragraph(f"<b>Câu {i}:</b> {question['question']}", styles['Normal']))
        for j, option in enumerate(question['options']):
            letter = chr(65 + j)
            content.append(Paragraph(f"{letter}) {option}", styles['Normal']))
        content.append(Spacer(1, 15))
    
    doc.build(content)
    pdf_data = buffer.getvalue()
    buffer.close()
    
    return pdf_data

def _create_html_fallback(exam: Dict[str, Any]) -> bytes:
    """Create HTML as fallback"""
    html_content = create_html_exam(exam)
    return html_content.encode('utf-8')

def create_html_exam(exam: Dict[str, Any]) -> str:
    """Enhanced HTML exam creation"""
    html_content = f"""
    <!DOCTYPE html>
    <html lang="vi">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{exam['title']}</title>
        <style>
            body {{
                font-family: 'Times New Roman', serif;
                max-width: 800px;
                margin: 0 auto;
                padding: 20px;
                line-height: 1.6;
                color: #333;
            }}
            
            .header {{
                text-align: center;
                margin-bottom: 30px;
                border-bottom: 2px solid #333;
                padding-bottom: 20px;
            }}
            
            .header h1 {{
                margin: 0;
                color: #2c3e50;
                font-size: 24px;
            }}
            
            .info {{
                display: flex;
                justify-content: space-between;
                margin: 10px 0;
                flex-wrap: wrap;
            }}
            
            .question {{
                margin: 20px 0;
                page-break-inside: avoid;
                border-left: 3px solid #3498db;
                padding-left: 15px;
            }}
            
            .question-number {{
                font-weight: bold;
                color: #e74c3c;
                font-size: 16px;
            }}
            
            .question-text {{
                font-weight: bold;
                margin: 10px 0;
                font-size: 14px;
            }}
            
            .options {{
                margin-left: 20px;
            }}
            
            .option {{
                margin: 8px 0;
                padding: 5px;
                background-color: #f8f9fa;
                border-radius: 4px;
            }}
            
            .answer-key {{
                margin-top: 30px;
                border-top: 2px solid #333;
                padding-top: 20px;
                background-color: #f8f9fa;
                padding: 20px;
                border-radius: 8px;
            }}
            
            .answer-item {{
                display: inline-block;
                margin: 5px 10px;
                font-weight: bold;
                background-color: #3498db;
                color: white;
                padding: 5px 10px;
                border-radius: 4px;
            }}
            
            .source-info {{
                background-color: #e8f4f8;
                padding: 10px;
                border-radius: 5px;
                margin-bottom: 20px;
                font-style: italic;
            }}
            
            @media print {{
                body {{ margin: 0; }}
                .question {{ page-break-inside: avoid; }}
                .info {{ flex-direction: column; }}
            }}
            
            @media (max-width: 600px) {{
                body {{ padding: 10px; }}
                .info {{ flex-direction: column; }}
                .question {{ margin: 15px 0; }}
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>{exam['title']}</h1>
            <div class="info">
                <span><strong>Số câu hỏi:</strong> {len(exam['questions'])}</span>
                <span><strong>Người tạo:</strong> {exam.get('created_by', 'Unknown')}</span>
                <span><strong>Ngày tạo:</strong> {datetime.now().strftime('%d/%m/%Y')}</span>
            </div>
    """
    
    if exam.get('description'):
        html_content += f'        <p><strong>Mô tả:</strong> {exam["description"]}</p>\n'
    
    # Add source info if available
    if exam.get('source'):
        source_text = {
            "AI": "Được tạo bằng AI",
            "RAG": "Được tạo từ tài liệu",
            "Manual": "Được tạo thủ công"
        }.get(exam['source'], exam['source'])
        
        html_content += f'        <div class="source-info">📚 Nguồn: {source_text}</div>\n'
    
    html_content += "    </div>\n\n"
    
    # Add questions with enhanced formatting
    for i, question in enumerate(exam['questions'], 1):
        difficulty_indicator = ""
        if question.get('difficulty'):
            difficulty_colors = {"easy": "#27ae60", "medium": "#f39c12", "hard": "#e74c3c"}
            color = difficulty_colors.get(question['difficulty'], "#333")
            difficulty_indicator = f'<span style="color: {color}; font-size: 12px;">[{question["difficulty"].upper()}]</span> '
        
        html_content += f"""    <div class="question">
        <div class="question-number">Câu {i}: {difficulty_indicator}</div>
        <div class="question-text">{question['question']}</div>
        <div class="options">
"""
        
        for j, option in enumerate(question['options']):
            letter = chr(65 + j)
            html_content += f'            <div class="option">{letter}) {option}</div>\n'
        
        html_content += "        </div>\n    </div>\n\n"
    
    # Enhanced answer key
    html_content += '    <div class="answer-key">\n        <h3>🔑 ĐÁP ÁN</h3>\n        <div>\n'
    
    for i, question in enumerate(exam['questions'], 1):
        correct_letter = chr(65 + question['correct'])
        html_content += f'            <span class="answer-item">Câu {i}: {correct_letter}</span>\n'
        if i % 8 == 0:  # Line break every 8 answers
            html_content += '            <br><br>\n'
    
    html_content += """        </div>
    </div>
    </body>
    </html>"""
    
    return html_content

def create_text_exam(exam: Dict[str, Any]) -> str:
    """Enhanced text exam creation"""
    lines = [
        "=" * 70,
        f"📝 ĐỀ THI: {exam['title']}".center(70),
        "=" * 70,
        "",
        f"📊 Số câu hỏi: {len(exam['questions'])}",
        f"👤 Người tạo: {exam.get('created_by', 'Unknown')}",
        f"📅 Ngày tạo: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
        ""
    ]
    
    if exam.get('description'):
        lines.extend([f"📝 Mô tả: {exam['description']}", ""])
    
    if exam.get('source'):
        source_text = {
            "AI": "🤖 Được tạo bằng AI",
            "RAG": "📚 Được tạo từ tài liệu",
            "Manual": "✍️ Được tạo thủ công"
        }.get(exam['source'], f"📄 Nguồn: {exam['source']}")
        lines.extend([source_text, ""])
    
    lines.extend(["─" * 70, ""])
    
    # Questions with enhanced formatting
    for i, question in enumerate(exam['questions'], 1):
        difficulty_marker = ""
        if question.get('difficulty'):
            difficulty_marker = f" [{question['difficulty'].upper()}]"
        
        lines.extend([
            f"❓ Câu {i}{difficulty_marker}: {question['question']}",
            ""
        ])
        
        for j, option in enumerate(question['options']):
            letter = chr(65 + j)
            lines.append(f"   {letter}) {option}")
        
        lines.extend(["", "─" * 50, ""])
    
    # Enhanced answer key
    lines.extend([
        "=" * 70,
        "🔑 ĐÁP ÁN".center(70),
        "=" * 70,
        ""
    ])
    
    answer_lines = []
    for i, question in enumerate(exam['questions'], 1):
        correct_letter = chr(65 + question['correct'])
        answer_lines.append(f"Câu {i:2d}: {correct_letter}")
        
        if i % 5 == 0:  # Group answers in rows of 5
            lines.append("  |  ".join(answer_lines))
            lines.append("")
            answer_lines = []
    
    if answer_lines:
        lines.append("  |  ".join(answer_lines))
    
    lines.extend(["", "=" * 70])
    
    return "\n".join(lines)

# Enhanced mobile utilities
def render_mobile_metric(label: str, value: str, delta: str = None, 
                        delta_color: str = "normal") -> None:
    """Render mobile-optimized metric"""
    delta_html = ""
    if delta:
        color = {"normal": "#666", "inverse": "#e74c3c", "off": "#666"}.get(delta_color, "#666")
        delta_html = f'<div style="font-size: 12px; color: {color};">{delta}</div>'
    
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 15px;
        border-radius: 10px;
        color: white;
        margin: 10px 0;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    ">
        <div style="font-size: 14px; opacity: 0.9;">{label}</div>
        <div style="font-size: 24px; font-weight: bold; margin: 5px 0;">{value}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)

def render_export_options(exam: Dict[str, Any]):
    """Enhanced export options with mobile support"""
    st.subheader("📤 Xuất Đề Thi")
    
    is_mobile = st.session_state.get('mobile_mode', False)
    
    if is_mobile:
        # Mobile: vertical layout
        if st.button("📄 Xuất PDF/HTML", use_container_width=True):
            _handle_export(exam, "pdf")
        
        if st.button("📋 Copy Text", use_container_width=True):
            _handle_export(exam, "text")
        
        if st.button("👁️ Preview", use_container_width=True):
            _handle_export(exam, "preview")
    else:
        # Desktop: horizontal layout
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📄 Xuất PDF/HTML", use_container_width=True):
                _handle_export(exam, "pdf")
        
        with col2:
            if st.button("📋 Copy Text", use_container_width=True):
                _handle_export(exam, "text")
        
        with col3:
            if st.button("👁️ Preview", use_container_width=True):
                _handle_export(exam, "preview")

def _handle_export(exam: Dict[str, Any], export_type: str):
    """Handle export operations"""
    if export_type == "pdf":
        with st.spinner("🔄 Đang tạo file..."):
            content = export_exam_pdf(exam)
            if content:
                filename = sanitize_filename(exam['title'])
                
                # Detect content type
                if content.startswith(b'%PDF'):
                    file_type, mime_type = "pdf", "application/pdf"
                elif content.startswith(b'<!DOCTYPE') or content.startswith(b'<html'):
                    file_type, mime_type = "html", "text/html"
                else:
                    file_type, mime_type = "txt", "text/plain"
                
                st.success(f"✅ Đã tạo {file_type.upper()} thành công!")
                
                st.download_button(
                    label=f"💾 Tải xuống {file_type.upper()}",
                    data=content,
                    file_name=f"{filename}.{file_type}",
                    mime=mime_type,
                    use_container_width=True
                )
            else:
                st.error("❌ Không thể tạo file")
    
    elif export_type == "text":
        text_content = create_text_exam(exam)
        st.text_area("📝 Nội dung đề thi:", value=text_content, height=400)
    
    elif export_type == "preview":
        _render_exam_preview(exam)

def _render_exam_preview(exam: Dict[str, Any]):
    """Render exam preview"""
    st.markdown("### 👁️ Preview Đề Thi")
    
    st.markdown(f"**{exam['title']}**")
    st.caption(f"📊 Số câu: {len(exam['questions'])} | 👤 Người tạo: {exam.get('created_by', 'Unknown')}")
    
    if exam.get('description'):
        st.info(f"📝 {exam['description']}")
    
    if exam.get('source'):
        source_text = {
            "AI": "🤖 AI Generation",
            "RAG": "📚 RAG from Documents", 
            "Manual": "✍️ Manual Creation"
        }.get(exam['source'], exam['source'])
        st.caption(f"📄 Nguồn: {source_text}")
    
    st.markdown("---")
    
    # Show questions
    for i, q in enumerate(exam['questions'][:3], 1):
        difficulty_emoji = {"easy": "🟢", "medium": "🟡", "hard": "🔴"}.get(q.get('difficulty', 'medium'), "⚪")
        
        st.markdown(f"**{difficulty_emoji} Câu {i}:** {q['question']}")
        
        for j, option in enumerate(q['options']):
            correct_marker = "✅" if j == q['correct'] else "⭕"
            st.write(f"   {correct_marker} {chr(65+j)}) {option}")
        
        if q.get('explanation'):
            st.info(f"💡 **Giải thích:** {q['explanation']}")
        
        st.markdown("---")
    
    if len(exam['questions']) > 3:
        st.caption(f"... và {len(exam['questions']) - 3} câu hỏi khác")

# Additional utility functions
def sanitize_filename(filename: str) -> str:
    """Enhanced filename sanitization"""
    import re
    
    # Remove/replace invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Remove extra spaces and dots
    filename = ' '.join(filename.split())
    filename = filename.strip('. ')
    
    # Limit length
    if len(filename) > 50:
        filename = filename[:47] + "..."
    
    return filename or "untitled"

def get_system_health() -> Dict[str, Any]:
    """Get system health status"""
    try:
        from database import db
        from ai_generator import get_ai_generator
        from rag_system import get_rag_system
        
        health = {
            "database": "✅ Healthy",
            "ai_generator": "✅ Available" if get_ai_generator().is_available() else "❌ Unavailable",
            "rag_system": "✅ Available" if get_rag_system().is_available() else "❌ Unavailable",
            "cache_size": len(st.session_state),
            "memory_usage": "Normal",  # Simplified
            "last_check": datetime.now().isoformat()
        }
        
        return health
        
    except Exception as e:
        logging.error(f"Health check failed: {e}")
        return {"status": "❌ Error", "error": str(e)}

@st.cache_data(ttl=300)
def get_cached_system_stats() -> Dict[str, Any]:
    """Get cached system statistics"""
    try:
        from database import db
        
        with db.get_connection() as conn:
            # Get basic stats
            users_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            exams_count = conn.execute("SELECT COUNT(*) FROM exams").fetchone()[0]
            results_count = conn.execute("SELECT COUNT(*) FROM results").fetchone()[0]
            
            # Get recent activity (last 7 days)
            week_ago = (datetime.now() - timedelta(days=7)).isoformat()
            recent_activity = conn.execute(
                "SELECT COUNT(*) FROM results WHERE created_at > ?", 
                (week_ago,)
            ).fetchone()[0]
            
            return {
                "total_users": users_count,
                "total_exams": exams_count,
                "total_attempts": results_count,
                "recent_activity": recent_activity,
                "avg_score": 0,  # Will be calculated separately
                "status": "✅ Healthy"
            }
            
    except Exception as e:
        logging.error(f"Stats retrieval failed: {e}")
        return {"status": "❌ Error", "error": str(e)}

@st.cache_data(ttl=300)
def cached_user_stats(username: str) -> Dict[str, Any]:
    """Cached user statistics"""
    try:
        from database import db
        return db.get_analytics(username)
    except Exception as e:
        logging.error(f"Cached user stats error: {e}")
        return {
            "total_attempts": 0,
            "avg_score": 0,
            "score_trend": "stable"
        }
    
# Add to utils.py

def render_latex_question(question_text: str) -> str:
    """Render question text with LaTeX support"""
    try:
        # Simple LaTeX processing
        import re
        
        # Replace inline math $...$ with LaTeX
        inline_pattern = r'\$([^$]+)\$'
        question_text = re.sub(inline_pattern, r'\\(\1\\)', question_text)
        
        # Replace display math $$...$$ with LaTeX
        display_pattern = r'\$\$([^$]+)\$\$'
        question_text = re.sub(display_pattern, r'\\[\1\\]', question_text)
        
        return question_text
        
    except Exception as e:
        logging.error(f"LaTeX processing error: {e}")
        return question_text

def create_html_exam_with_latex(exam: Dict[str, Any]) -> str:
    """Enhanced HTML exam creation with LaTeX support"""
    
    # Add MathJax for LaTeX rendering
    mathjax_script = """
    <script src="https://polyfill.io/v3/polyfill.min.js?features=es6"></script>
    <script id="MathJax-script" async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
    <script>
    MathJax = {
        tex: {
            inlineMath: [['$', '$'], ['\\(', '\\)']],
            displayMath: [['$$', '$$'], ['\\[', '\\]']]
        }
    };
    </script>
    """
    
    # Original HTML creation logic with MathJax
    html_content = create_html_exam(exam)
    
    # Insert MathJax script into head
    html_content = html_content.replace('<head>', f'<head>\n{mathjax_script}')
    
    return html_content

# Language support
SUPPORTED_LANGUAGES = {
    'vi': {
        'name': '🇻🇳 Tiếng Việt',
        'question_prefix': 'Câu',
        'answer_key': 'ĐÁP ÁN',
        'explanation': 'Giải thích',
        'time': 'Thời gian',
        'score': 'Điểm số'
    },
    'en': {
        'name': '🇺🇸 English',
        'question_prefix': 'Question',
        'answer_key': 'ANSWER KEY',
        'explanation': 'Explanation',
        'time': 'Time',
        'score': 'Score'
    }
}

def get_language_config(language: str = 'vi') -> Dict[str, str]:
    """Get language configuration"""
    return SUPPORTED_LANGUAGES.get(language, SUPPORTED_LANGUAGES['vi'])


# Constants and configurations
MOBILE_BREAKPOINT = 768
DEFAULT_CACHE_TTL = 300
MAX_CACHE_ENTRIES = 100

DIFFICULTY_SETTINGS = {
    "easy": {
        "label": "🟢 Dễ",
        "description": "Kiến thức cơ bản, dễ hiểu",
        "color": "#27ae60",
        "time_multiplier": 1.2
    },
    "medium": {
        "label": "🟡 Trung bình", 
        "description": "Cần suy nghĩ và phân tích",
        "color": "#f39c12",
        "time_multiplier": 1.0
    },
    "hard": {
        "label": "🔴 Khó",
        "description": "Cần hiểu sâu và tư duy logic",
        "color": "#e74c3c",
        "time_multiplier": 0.8
    }
}

# Export commonly used functions
__all__ = [
    'setup_page_config',
    'initialize_session_state', 
    'detect_mobile_device',
    'calculate_score',
    'get_grade_text',
    'format_time',
    'format_datetime',
    'export_exam_pdf',
    'render_export_options',
    'create_html_exam',
    'create_text_exam',
    'render_mobile_metric',
    'sanitize_filename',
    'get_system_health',
    'get_cached_system_stats',
    'PerformanceMonitor',
    'get_performance_monitor'
]
