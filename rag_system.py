""" RAG System with ChromaDB and OpenAI Embeddings """

import streamlit as st
import chromadb
from chromadb.config import Settings
import openai
from typing import List, Dict, Any, Optional, Union
import hashlib
import json
import time
from datetime import datetime
import re
import logging
from database import db

class RAGSystem:
    """Retrieval Augmented Generation system"""

    def __init__(self):
        self.client = None
        self.collection = None
        self.embeddings_model = "text-embedding-3-small"
        self._initialize_chromadb()

    def _initialize_chromadb(self):
        """Initialize ChromaDB client"""
        try:
            from pathlib import Path
            persist_directory = Path("data/chromadb")
            persist_directory.mkdir(parents=True, exist_ok=True)
            
            self.client = chromadb.PersistentClient(
                path=str(persist_directory),
                settings=Settings(anonymized_telemetry=False)
            )

            self.collection = self.client.get_or_create_collection(
                name="exam_documents",
                metadata={"description": "Knowledge base for exam generation"}
            )
            logging.info("ChromaDB initialized successfully")
        except Exception as e:
            logging.error(f"ChromaDB initialization failed: {e}")
            self.client = None

    def is_available(self) -> bool:
        """Check if RAG system is available"""
        return self.client is not None and self._check_openai_key()

    def _check_openai_key(self) -> bool:
        """Check if OpenAI API key is available"""
        try:
            api_key = st.secrets.get("OPENAI_TOKEN")
            return api_key and api_key.startswith(('sk-', 'sk-proj-'))
        except:
            return False

    def _get_openai_client(self):
        """Get OpenAI client"""
        api_key = st.secrets.get("OPENAI_TOKEN")
        return openai.OpenAI(api_key=api_key)

    def _create_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Create embeddings for texts"""
        try:
            client = self._get_openai_client()
            batch_size = 20
            all_embeddings = []
            
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i+batch_size]
                response = client.embeddings.create(
                    model=self.embeddings_model,
                    input=batch
                )
                all_embeddings.extend([data.embedding for data in response.data])
                
                if i + batch_size < len(texts):
                    time.sleep(0.5)
                    
            return all_embeddings
        except Exception as e:
            logging.error(f"Embedding creation failed: {e}")
            return []

    def add_document(self, title: str, content: str, username: str, metadata: Dict = None) -> bool:
        """Enhanced document addition with better error handling"""
        if not self.is_available():
            logging.error("RAG system not available")
            return False

        try:
            if metadata is None:
                metadata = {}

            # Validate inputs
            if not title.strip():
                raise ValueError("Title không được để trống")
            
            if not content.strip():
                raise ValueError("Content không được để trống")
                
            if len(content.strip()) < 50:
                raise ValueError("Content quá ngắn (tối thiểu 50 ký tự)")

            # Generate document ID
            doc_id = hashlib.md5(f"{title}_{username}_{time.time()}".encode()).hexdigest()

            # Prepare metadata
            base_metadata = {
                "title": title,
                "username": username,
                "created_at": datetime.now().isoformat(),
                "document_id": doc_id
            }
            
            full_metadata = {**base_metadata, **metadata}

            # Split into chunks
            chunk_size = metadata.get("chunk_size", 1000)
            overlap = metadata.get("overlap", 200)
            
            chunks = self._split_text(content, chunk_size, overlap)
            logging.info(f"Split document into {len(chunks)} chunks")

            # Create embeddings
            with st.spinner("🤖 Đang tạo embeddings..."):
                embeddings = self._create_embeddings(chunks)

            if not embeddings:
                raise Exception("Không thể tạo embeddings")

            # Add to ChromaDB
            ids = [f"{doc_id}_{i}" for i in range(len(chunks))]
            
            chunks_metadata = []
            for i in range(len(chunks)):
                chunk_meta = dict(full_metadata)
                chunk_meta.update({
                    "chunk_index": i,
                    "total_chunks": len(chunks),
                    "content_preview": chunks[i][:100] + "..." if len(chunks[i]) > 100 else chunks[i]
                })
                chunks_metadata.append(chunk_meta)

            # Add to collection
            self.collection.add(
                embeddings=embeddings,
                documents=chunks,
                metadatas=chunks_metadata,
                ids=ids
            )

            # Add to SQLite database
            import pickle
            db.add_document(
                title=title,
                content=content,
                embeddings=pickle.dumps(embeddings[0]),
                username=username,
                metadata=json.dumps(full_metadata)
            )

            logging.info(f"Document '{title}' added successfully with {len(chunks)} chunks")
            return True

        except Exception as e:
            logging.error(f"Document addition failed: {e}")
            # Store error for UI display
            st.session_state.upload_error = str(e)
            return False

    def _split_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Split text into overlapping chunks"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk = ' '.join(words[i:i + chunk_size])
            if chunk.strip():
                chunks.append(chunk)
                
        return chunks or [text]

    def search_similar(self, query: str, n_results: int = 5, username: str = None) -> List[Dict]:
        """Search for similar content"""
        if not self.is_available():
            return []

        try:
            if username:
                db.add_rag_stat("search", username, topic=query[:50])
                
            query_embedding = self._create_embeddings([query])
            
            if not query_embedding:
                return []
                
            where_filter = None
            if username:
                where_filter = {"username": username}
                
            results = self.collection.query(
                query_embeddings=query_embedding,
                n_results=n_results,
                where=where_filter,
                include=["documents", "metadatas", "distances"]
            )
            
            similar_docs = []
            for i, doc in enumerate(results['documents'][0]):
                similar_docs.append({
                    "content": doc,
                    "metadata": results['metadatas'][0][i],
                    "similarity": 1 - results['distances'][0][i]
                })
                
            return similar_docs
            
        except Exception as e:
            logging.error(f"Search failed: {e}")
            return []

    def generate_rag_questions(self, topic: str, num_questions: int = 5, 
                            difficulty: str = "medium", username: str = None,
                            chunk_content: str = None, doc_id: int = None) -> List[Dict]:
        """Generate questions using RAG"""
        if not self.is_available():
            return []

        try:
            if chunk_content:
                context = chunk_content
                similar_docs = []
            else:
                similar_docs = self.search_similar(topic, n_results=3, username=username)
                
                if not similar_docs:
                    return []
                
                context = "\n\n".join([doc["content"] for doc in similar_docs])
            
            prompt = f""" 
            Dựa trên tài liệu được cung cấp, tạo {num_questions} câu hỏi trắc nghiệm về "{topic}" với độ khó {difficulty}.

            **NGỮ CẢNH TÀI LIỆU:** 
            {context[:3000]}

            **YÊU CẦU:** 
            - Tạo câu hỏi CHÍNH XÁC dựa trên nội dung tài liệu
            - Độ khó: {difficulty} ({self._get_difficulty_description(difficulty)})
            - Mỗi câu có 4 đáp án (A, B, C, D)
            - Đáp án phải chính xác theo tài liệu
            - Giải thích đáp án phải rõ ràng và dẫn chiếu tới tài liệu

            **ĐỊNH DẠNG:** 
            1. [Câu hỏi dựa trên tài liệu]
            A) [Đáp án A - hợp lý, rõ ràng]
            B) [Đáp án B - hợp lý, rõ ràng]
            C) [Đáp án C - hợp lý, rõ ràng]
            D) [Đáp án D - hợp lý, rõ ràng]
            Đáp án đúng: [A/B/C/D]
            Giải thích: [Giải thích dựa trên tài liệu, trích dẫn cụ thể nếu có thể]
            """

            client = self._get_openai_client()
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "Bạn là chuyên gia tạo câu hỏi trắc nghiệm chất lượng cao từ tài liệu học thuật tiếng Việt."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=3000
            )

            content = response.choices[0].message.content
            questions = self._parse_rag_questions(content)
            
            for question in questions:
                question["source"] = "RAG"
                if similar_docs:
                    question["source_docs"] = [doc["metadata"].get("title", "Không có tiêu đề") for doc in similar_docs]
                    question["source_doc_ids"] = [doc["metadata"].get("document_id", "") for doc in similar_docs]

            if username:
                db.add_rag_stat("generate", username, document_id=doc_id, topic=topic)
            
            logging.info(f"Generated {len(questions)} RAG questions for topic: {topic}")
            return questions

        except Exception as e:
            logging.error(f"RAG question generation failed: {e}")
            return []

    def _parse_rag_questions(self, content: str) -> List[Dict]:
        """Parse RAG-generated questions"""
        questions = []
        
        try:
            question_blocks = re.split(r'\n\s*\d+\.\s*', content)
            
            for block in question_blocks[1:]:
                if not block.strip():
                    continue
                
                lines = [line.strip() for line in block.split('\n') if line.strip()]
                if len(lines) < 6:
                    continue
                
                question_text = lines[0].strip()
                
                options = []
                for i in range(1, 5):
                    if i < len(lines):
                        option = re.sub(r'^[A-D]\)\s*', '', lines[i])
                        options.append(option)
                
                correct_answer = 0
                explanation = ""
                
                for line in lines[5:]:
                    if line.startswith("Đáp án đúng:"):
                        answer_match = re.search(r'[A-D]', line)
                        if answer_match:
                            correct_answer = ord(answer_match.group()) - ord('A')
                    elif line.startswith("Giải thích:"):
                        explanation = line.replace("Giải thích:", "").strip()
                        
                if len(options) == 4:
                    questions.append({
                        "question": question_text,
                        "options": options,
                        "correct": correct_answer,
                        "explanation": explanation,
                        "difficulty": "medium"
                    })
                    
        except Exception as e:
            logging.error(f"RAG question parsing failed: {e}")
            
        return questions

    def _get_difficulty_description(self, difficulty: str) -> str:
        """Get Vietnamese description for difficulty level"""
        descriptions = {
            "easy": "dễ, phù hợp cho người mới học, kiến thức cơ bản",
            "medium": "trung bình, cần hiểu bài, suy nghĩ một chút",
            "hard": "khó, cần hiểu sâu, phân tích kỹ, ứng dụng kiến thức"
        }
        return descriptions.get(difficulty, "trung bình")
        
    def delete_document(self, doc_id: Union[int, str], username: str) -> bool:
        """Delete document from knowledge base"""
        if not self.is_available():
            return False
            
        try:
            doc = db.get_document_content(doc_id)
            
            if not doc:
                return False
                
            if doc.get('uploaded_by') != username:
                logging.warning(f"User {username} has no permission to delete document {doc_id}")
                return False
                
            document_id = None
            try:
                metadata = json.loads(doc.get('metadata', '{}'))
                document_id = metadata.get('document_id')
            except:
                pass
                
            if document_id:
                results = self.collection.get(
                    where={"document_id": document_id}
                )
                
                if results and results.get("ids"):
                    self.collection.delete(ids=results["ids"])
                
            if db.delete_document(doc_id, username):
                logging.info(f"Document {doc_id} deleted by user {username}")
                return True
            return False
                
        except Exception as e:
            logging.error(f"Delete document error: {e}")
            return False

    def get_document_stats(self, username: str = None) -> Dict[str, Any]:
        """Get knowledge base statistics"""
        if not self.is_available():
            return {"available": False, "total_documents": 0, "total_chunks": 0}

        try:
            total_chunks = self.collection.count()
            
            user_documents = 0
            if username:
                try:
                    results = self.collection.get(
                        where={"username": username},
                        limit=1000  # Increase limit to get more accurate count
                    )
                    if results and "metadatas" in results:
                        doc_ids = set()
                        for metadata in results["metadatas"]:
                            if "document_id" in metadata:
                                doc_ids.add(metadata["document_id"])
                        user_documents = len(doc_ids)
                except:
                    user_documents = 0
            
            usage_stats = db.get_rag_stats(username)
            
            return {
                "available": True,
                "total_documents": usage_stats["total_documents"],
                "total_chunks": total_chunks,
                "user_documents": user_documents,
                "total_searches": usage_stats["total_searches"],
                "questions_generated": usage_stats["questions_generated"],
                "document_types": usage_stats["document_types"],
                "popular_topics": usage_stats["popular_topics"]
            }
            
        except Exception as e:
            logging.error(f"Stats retrieval failed: {e}")
            return {"available": False, "total_documents": 0, "total_chunks": 0}

# Global instance
@st.cache_resource
def get_rag_system():
    """Get cached RAG system instance"""
    return RAGSystem()
