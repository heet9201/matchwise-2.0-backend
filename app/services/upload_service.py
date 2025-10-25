"""
Upload Service
"""

import os
import shutil
from datetime import datetime
from typing import Optional
from uuid import uuid4
from fastapi import UploadFile, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document
from app.core.document_processing.document_normalizer import DocumentNormalizer


class UploadService:
    """Service for handling document uploads"""
    
    UPLOAD_DIR = "uploads"
    ALLOWED_EXTENSIONS = {
        'pdf', 'doc', 'docx', 'txt', 'jpg', 'jpeg', 'png', 
        'gif', 'bmp', 'tiff', 'webp'
    }
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.normalizer = DocumentNormalizer()
        
        # Ensure upload directory exists
        os.makedirs(self.UPLOAD_DIR, exist_ok=True)
    
    async def save_file(
        self, 
        file: UploadFile, 
        user_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None
    ) -> Document:
        """Save uploaded file and create database record"""
        
        # Validate file
        await self._validate_file(file)
        
        # Generate unique filename
        file_ext = file.filename.split('.')[-1].lower()
        unique_filename = f"{uuid4()}.{file_ext}"
        file_path = os.path.join(self.UPLOAD_DIR, unique_filename)
        
        # Save file to disk
        try:
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to save file: {str(e)}"
            )
        
        # Get file size
        file_size = os.path.getsize(file_path)
        
        # Parse document to get initial content
        try:
            parsed_data = self.normalizer.parse_file(file_path)
            content = parsed_data.get('text', '')
        except Exception as e:
            content = ''
            print(f"Warning: Failed to parse document: {str(e)}")
        
        # Create database record
        document = Document(
            user_id=user_id,
            filename=file.filename,
            original_filename=file.filename,
            file_path=file_path,
            file_type=file_ext,
            file_size=file_size,
            title=title or file.filename,
            description=description,
            content=content,
            status='uploaded'
        )
        
        self.db.add(document)
        await self.db.commit()
        await self.db.refresh(document)
        
        return document
    
    async def save_text(
        self,
        text: str,
        user_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None
    ) -> Document:
        """Save text content directly"""
        
        if len(text) < 10:
            raise HTTPException(
                status_code=400,
                detail="Text content too short (minimum 10 characters)"
            )
        
        if len(text) > 50000:
            raise HTTPException(
                status_code=400,
                detail="Text content too long (maximum 50,000 characters)"
            )
        
        # Generate unique filename for text
        unique_filename = f"{uuid4()}.txt"
        file_path = os.path.join(self.UPLOAD_DIR, unique_filename)
        
        # Save text to file
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(text)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to save text: {str(e)}"
            )
        
        file_size = len(text.encode('utf-8'))
        
        # Create database record
        document = Document(
            user_id=user_id,
            filename=title or "Text Document",
            original_filename=title or "text_input.txt",
            file_path=file_path,
            file_type='txt',
            file_size=file_size,
            title=title or "Text Document",
            description=description,
            content=text,
            status='uploaded'
        )
        
        self.db.add(document)
        await self.db.commit()
        await self.db.refresh(document)
        
        return document
    
    async def get_document(self, document_id: str, user_id: str) -> Optional[Document]:
        """Get document by ID"""
        query = select(Document).where(
            Document.id == document_id,
            Document.user_id == user_id
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def get_documents(
        self,
        user_id: str,
        page: int = 1,
        page_size: int = 10
    ) -> tuple[list[Document], int]:
        """Get user's documents with pagination"""
        
        # Get total count
        count_query = select(Document).where(Document.user_id == user_id)
        count_result = await self.db.execute(count_query)
        total = len(count_result.all())
        
        # Get paginated documents
        offset = (page - 1) * page_size
        query = (
            select(Document)
            .where(Document.user_id == user_id)
            .order_by(Document.created_at.desc())
            .limit(page_size)
            .offset(offset)
        )
        result = await self.db.execute(query)
        documents = result.scalars().all()
        
        return documents, total
    
    async def delete_document(self, document_id: str, user_id: str) -> bool:
        """Delete document"""
        document = await self.get_document(document_id, user_id)
        
        if not document:
            return False
        
        # Delete file from disk
        try:
            if os.path.exists(document.file_path):
                os.remove(document.file_path)
        except Exception as e:
            print(f"Warning: Failed to delete file: {str(e)}")
        
        # Delete from database
        await self.db.delete(document)
        await self.db.commit()
        
        return True
    
    async def _validate_file(self, file: UploadFile):
        """Validate uploaded file"""
        
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        # Check extension
        file_ext = file.filename.split('.')[-1].lower()
        if file_ext not in self.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"File type not allowed. Allowed types: {', '.join(self.ALLOWED_EXTENSIONS)}"
            )
        
        # Check file size (read first chunk to estimate)
        file.file.seek(0, 2)  # Seek to end
        file_size = file.file.tell()
        file.file.seek(0)  # Reset to beginning
        
        if file_size > self.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Maximum size: {self.MAX_FILE_SIZE / (1024*1024)}MB"
            )
