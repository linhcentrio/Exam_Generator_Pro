""" Enhanced AI Generator with better error handling and performance """

import streamlit as st
import re
import json
from typing import List, Dict, Optional, Any
import logging
from openai import OpenAI
import time

class AIGenerator:
    """Enhanced AI powered question generation system"""

    _instance = None
    _client = None
    _initialized = False

    def __new__(cls):
        """Singleton pattern to prevent multiple instances"""
        if cls._instance is None:
            cls._instance = super(AIGenerator, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        """Initialize AI generator only once"""
        if AIGenerator._initialized:
            return

        self.model = "gpt-4o-mini"
        self.temperature = 0.7
        self.max_tokens = 3000
        self.rate_limit_delay = 1  # seconds between requests
        self.last_request_time = 0
        
        # Performance tracking
        self.request_count = 0
        self.error_count = 0
        
        # Mark as initialized to prevent re-initialization
        AIGenerator._initialized = True
        logging.info("Enhanced AIGenerator initialized (singleton)")

    @property
    def client(self):
        """Lazy loading OpenAI client with connection pooling"""
        if AIGenerator._client is None:
            AIGenerator._client = self._create_client()
        return AIGenerator._client

    def _create_client(self):
        """Create OpenAI client with enhanced configuration"""
        try:
            # Get API key from secrets
            api_key = st.secrets.get("OPENAI_TOKEN")

            if not api_key:
                logging.warning("OpenAI API key not found in secrets")
                return None

            # Validate API key format
            if not api_key.startswith(('sk-', 'sk-proj-')):
                logging.error("Invalid OpenAI API key format")
                return None

            # Create client with timeout and retry configuration
            client = OpenAI(
                api_key=api_key,
                timeout=30.0,  # 30 second timeout
                max_retries=3   # Retry failed requests
            )

            logging.info("Enhanced OpenAI client created successfully")
            return client

        except Exception as e:
            logging.error(f"Failed to create OpenAI client: {e}")
            return None

    def _rate_limit_check(self):
        """Implement rate limiting to avoid API limits"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.rate_limit_delay:
            sleep_time = self.rate_limit_delay - time_since_last
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()

    def _test_connection_if_needed(self):
        """Test connection only when actually making first API call"""
        if not hasattr(self, '_connection_tested'):
            try:
                if self.client:
                    self._rate_limit_check()
                    response = self.client.chat.completions.create(
                        model=self.model,
                        messages=[{"role": "user", "content": "Test"}],
                        max_tokens=5
                    )
                    self._connection_tested = True
                    logging.info("OpenAI connection verified")
            except Exception as e:
                logging.error(f"OpenAI connection test failed: {e}")
                raise

    def is_available(self) -> bool:
        """Check if AI generator is available with connection test"""
        if self.client is None:
            return False
        
        try:
            # Quick test if not already tested
            if not hasattr(self, '_connection_tested'):
                self._test_connection_if_needed()
            return True
        except:
            return False

    def generate_questions(self, topic: str, num_questions: int, difficulty: str = "medium", 
                          answer_count: int = 4, include_explanation: bool = True) -> List[Dict[str, Any]]:
        """Enhanced question generation with better error handling"""

        if not self.is_available():
            st.error("❌ AI Generator không khả dụng. Vui lòng kiểm tra cấu hình OpenAI API key.")
            return []

        try:
            # Rate limiting
            self._rate_limit_check()
            
            # Test connection only on first actual use
            self._test_connection_if_needed()

            # Create enhanced prompt
            prompt = self._create_enhanced_prompt(topic, num_questions, difficulty, answer_count, include_explanation)

            # Call OpenAI API with enhanced configuration
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system", 
                        "content": "Bạn là chuyên gia tạo câu hỏi trắc nghiệm chất lượng cao cho giáo dục. "
                                  "Hãy tạo câu hỏi chính xác, rõ ràng và phù hợp với độ khó yêu cầu."
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                presence_penalty=0.1,  # Encourage diverse questions
                frequency_penalty=0.1   # Reduce repetition
            )

            # Extract and parse response
            content = response.choices[0].message.content
            questions = self._parse_questions_enhanced(content, answer_count)

            # Update performance tracking
            self.request_count += 1
            
            # Validate questions quality
            validated_questions = self._validate_questions_quality(questions)

            logging.info(f"Generated {len(validated_questions)} high-quality questions for topic: {topic}")
            return validated_questions

        except Exception as e:
            self.error_count += 1
            logging.error(f"Enhanced error generating questions: {e}")
            
            # User-friendly error messages
            if "rate_limit" in str(e).lower():
                st.error("⏱️ API rate limit reached. Please wait a moment and try again.")
            elif "insufficient_quota" in str(e).lower():
                st.error("💳 API quota exceeded. Please check your OpenAI account.")
            elif "invalid_api_key" in str(e).lower():
                st.error("🔑 Invalid API key. Please check your configuration.")
            else:
                st.error(f"❌ Lỗi tạo câu hỏi: {str(e)[:100]}...")
            
            return []

    def _create_enhanced_prompt(self, topic: str, num_questions: int, difficulty: str, 
                               answer_count: int, include_explanation: bool) -> str:
        """Create enhanced prompt with better instructions"""

        # Enhanced difficulty descriptions
        difficulty_descriptions = {
            "easy": "dễ hiểu, kiến thức cơ bản, phù hợp với người mới bắt đầu",
            "medium": "trung bình, cần suy nghĩ và phân tích, kiến thức trung cấp", 
            "hard": "khó, cần hiểu sâu và tư duy logic cao, kiến thức nâng cao"
        }

        difficulty_desc = difficulty_descriptions.get(difficulty, "trung bình")

        # Create options template
        option_labels = [chr(65 + i) for i in range(answer_count)]
        options_template = "\n".join([f"{label}) [Đáp án {label} - rõ ràng và cụ thể]" for label in option_labels])

        # Enhanced explanation requirement
        explanation_text = """
Giải thích: [Giải thích ngắn gọn 30-50 từ tại sao đáp án này đúng và các đáp án khác sai]""" if include_explanation else ""

        prompt = f"""Tạo {num_questions} câu hỏi trắc nghiệm CHẤT LƯỢNG CAO về chủ đề "{topic}" với độ khó {difficulty} ({difficulty_desc}).

**YÊU CẦU CHẤT LƯỢNG:**
1. Câu hỏi phải RÕ RÀNG, CHÍNH XÁC, không mơ hồ
2. Đáp án đúng phải HOÀN TOÀN chính xác và không gây tranh cãi
3. Các đáp án sai phải HỢP LÝ nhưng rõ ràng sai, tạo sự phân tán tốt
4. Tránh đáp án quá hiển nhiên hoặc quá khó đoán
5. Nội dung phù hợp với văn hóa và giáo dục Việt Nam
6. Mỗi câu hỏi phải độc lập và không lặp lại nội dung

**ĐỊNH DẠNG CHÍNH XÁC (BẮT BUỘC tuân thủ):**

1. [Câu hỏi đầu tiên - rõ ràng và cụ thể về {topic}]
{options_template}
Đáp án đúng: [Chữ cái của đáp án đúng]{explanation_text}

2. [Câu hỏi thứ hai - rõ ràng và cụ thể về {topic}]
{options_template}
Đáp án đúng: [Chữ cái của đáp án đúng]{explanation_text}

**LƯU Ý QUAN TRỌNG:**
- Đảm bảo tất cả {num_questions} câu hỏi đều liên quan trực tiếp đến "{topic}"
- Độ khó {difficulty}: {difficulty_desc}
- Mỗi câu có đúng {answer_count} đáp án
- Đáp án đúng phải được đánh dấu rõ ràng"""

        if include_explanation:
            prompt += """
- Giải thích phải ngắn gọn (30-50 từ), logic, dễ hiểu và chính xác"""

        return prompt

    def _parse_questions_enhanced(self, content: str, answer_count: int) -> List[Dict[str, Any]]:
        """Enhanced question parsing with better error handling"""
        questions = []

        try:
            # Clean content
            content = content.strip()
            
            # Split content into question blocks with improved regex
            blocks = re.split(r'\n\s*(?=\d+\.\s)', content)

            for block in blocks:
                if not block.strip():
                    continue

                question = self._parse_single_question_enhanced(block, answer_count)
                if question and self._validate_single_question(question, answer_count):
                    questions.append(question)

            # Log parsing results
            if len(questions) < len(blocks) - 1:  # -1 for empty first block
                logging.warning(f"Parsed {len(questions)} valid questions from {len(blocks)-1} blocks")

            return questions

        except Exception as e:
            logging.error(f"Enhanced error parsing questions: {e}")
            return []

    def _parse_single_question_enhanced(self, block: str, answer_count: int) -> Optional[Dict[str, Any]]:
        """Enhanced single question parsing"""
        try:
            lines = [line.strip() for line in block.split('\n') if line.strip()]

            if len(lines) < 6:  # Minimum: question + 4 options + answer
                return None

            # Extract question text with improved regex
            question_match = re.match(r'^\d+\.\s*(.+?)(?:\?|$)', lines[0])
            if not question_match:
                return None

            question_text = question_match.group(1).strip()
            if not question_text.endswith('?'):
                question_text += '?'

            # Extract answer options with improved parsing
            options = []
            correct_answer = 0
            explanation = ""

            # Parse options
            option_start = 1
            for i in range(option_start, min(option_start + answer_count, len(lines))):
                if i >= len(lines):
                    break
                    
                line = lines[i]
                option_match = re.match(r'^([A-Z])\)\s*(.+)', line)
                if option_match:
                    option_text = option_match.group(2).strip()
                    # Clean up option text
                    option_text = re.sub(r'\[.*?\]', '', option_text).strip()
                    options.append(option_text)

            # Find correct answer and explanation
            for i in range(len(lines)):
                line = lines[i]
                
                # Parse correct answer
                if "Đáp án đúng:" in line:
                    correct_match = re.search(r'Đáp án đúng:\s*([A-Z])', line)
                    if correct_match:
                        correct_letter = correct_match.group(1)
                        correct_answer = ord(correct_letter) - ord('A')
                
                # Parse explanation
                elif "Giải thích:" in line:
                    explanation = line.split("Giải thích:", 1)[1].strip()

            # Validate parsed data
            if (len(options) == answer_count and 
                0 <= correct_answer < answer_count and
                len(question_text) >= 10):
                
                return {
                    "question": question_text,
                    "options": options,
                    "correct": correct_answer,
                    "explanation": explanation if explanation else None,
                    "difficulty": "medium",  # Default difficulty
                    "source": "AI"
                }

            return None

        except Exception as e:
            logging.error(f"Enhanced error parsing single question: {e}")
            return None

    def _validate_single_question(self, question: Dict[str, Any], expected_answer_count: int) -> bool:
        """Enhanced single question validation"""
        try:
            # Check required fields
            required_fields = ["question", "options", "correct"]
            if not all(key in question for key in required_fields):
                return False

            # Validate question text
            question_text = question["question"]
            if not question_text or len(question_text.strip()) < 10:
                return False

            # Validate options
            options = question["options"]
            if (not isinstance(options, list) or 
                len(options) != expected_answer_count):
                return False

            # Check each option
            for option in options:
                if not isinstance(option, str) or len(option.strip()) < 2:
                    return False

            # Validate correct answer
            correct = question["correct"]
            if (not isinstance(correct, int) or 
                not (0 <= correct < len(options))):
                return False

            # Check for duplicate options (case-insensitive)
            option_set = set(opt.lower().strip() for opt in options)
            if len(option_set) != len(options):
                return False

            # Additional quality checks
            if not self._check_question_quality(question):
                return False

            return True

        except Exception:
            return False

    def _check_question_quality(self, question: Dict[str, Any]) -> bool:
        """Check question quality metrics"""
        try:
            question_text = question["question"].lower()
            options = [opt.lower() for opt in question["options"]]
            
            # Check if question is too generic
            generic_words = ["what", "which", "how", "when", "where", "who"]
            if not any(word in question_text for word in generic_words):
                return False
            
            # Check option diversity (shouldn't be too similar)
            for i, opt1 in enumerate(options):
                for j, opt2 in enumerate(options[i+1:], i+1):
                    # Simple similarity check
                    common_words = set(opt1.split()) & set(opt2.split())
                    if len(common_words) > len(opt1.split()) * 0.7:  # 70% similarity
                        return False
            
            return True
            
        except:
            return True  # If quality check fails, still accept the question

    def _validate_questions_quality(self, questions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Validate and filter questions for quality"""
        validated_questions = []
        
        for question in questions:
            if self._final_quality_check(question):
                validated_questions.append(question)
        
        return validated_questions

    def _final_quality_check(self, question: Dict[str, Any]) -> bool:
        """Final quality check before returning questions"""
        try:
            # Check question length (not too short or too long)
            q_len = len(question["question"])
            if q_len < 15 or q_len > 200:
                return False
            
            # Check option lengths
            for option in question["options"]:
                opt_len = len(option)
                if opt_len < 3 or opt_len > 100:
                    return False
            
            # Check explanation if present
            if question.get("explanation"):
                exp_len = len(question["explanation"])
                if exp_len < 10 or exp_len > 200:
                    question["explanation"] = None  # Remove bad explanation
            
            return True
            
        except:
            return False

    def generate_explanation(self, question: str, correct_answer: str, user_answer: str = None) -> str:
        """Enhanced explanation generation"""

        if not self.is_available():
            return "Giải thích không khả dụng (AI Generator không hoạt động)"

        try:
            self._rate_limit_check()
            self._test_connection_if_needed()

            # Create enhanced prompt for explanation
            prompt = f"""Tạo giải thích NGẮN GỌN và DỄ HIỂU cho câu hỏi trắc nghiệm:

Câu hỏi: {question}
Đáp án đúng: {correct_answer}"""

            if user_answer and user_answer != correct_answer:
                prompt += f"""
Người dùng đã chọn: {user_answer}

Yêu cầu:
1. Giải thích TẠI SAO đáp án đúng là chính xác (20-30 từ)
2. Giải thích TẠI SAO đáp án người dùng chọn không đúng (10-20 từ)
3. Tổng cộng không quá 50 từ
4. Sử dụng ngôn ngữ đơn giản, dễ hiểu"""
            else:
                prompt += """

Yêu cầu:
1. Giải thích ngắn gọn tại sao đáp án này đúng (30-50 từ)
2. Sử dụng ngôn ngữ đơn giản, dễ hiểu
3. Tập trung vào điểm chính"""

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "Bạn là giáo viên giải thích câu hỏi một cách ngắn gọn và dễ hiểu."
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                temperature=0.3,  # Lower temperature for explanations
                max_tokens=150    # Shorter explanations
            )

            explanation = response.choices[0].message.content.strip()
            
            # Validate explanation length
            if len(explanation) > 200:
                explanation = explanation[:197] + "..."

            return explanation

        except Exception as e:
            logging.error(f"Enhanced error generating explanation: {e}")
            return "Không thể tạo giải thích. Vui lòng thử lại sau."

    def get_performance_stats(self) -> Dict[str, Any]:
        """Enhanced performance statistics"""
        return {
            "available": self.is_available(),
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "initialized": AIGenerator._initialized,
            "connection_tested": hasattr(self, '_connection_tested'),
            "request_count": self.request_count,
            "error_count": self.error_count,
            "error_rate": self.error_count / max(self.request_count, 1) * 100,
            "rate_limit_delay": self.rate_limit_delay
        }

    def clear_cache(self):
        """Clear internal cache and reset connection"""
        AIGenerator._client = None
        if hasattr(self, '_connection_tested'):
            delattr(self, '_connection_tested')
        logging.info("AI Generator cache cleared")

# Enhanced cached instance function
@st.cache_resource
def get_ai_generator():
    """Get cached enhanced AI generator instance"""
    return AIGenerator()
