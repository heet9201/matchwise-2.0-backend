"""
Detection Service
"""

from typing import Optional, Dict, List
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.upload_service import UploadService
from app.core.ai_engine.content_detector import ContentDetector
from app.core.ai_engine.attribute_extractor import AttributeExtractor
from app.core.ai_engine.comparison_suggester import ComparisonSuggester
from app.models.document import Document


class DetectionService:
    """Service for document detection and analysis"""
    
    SUPPORTED_TYPES = [
        {
            "type": "resume",
            "name": "Resume/CV",
            "description": "Professional resumes and curriculum vitae",
            "icon": "📄"
        },
        {
            "type": "job_description",
            "name": "Job Description",
            "description": "Job postings and position descriptions",
            "icon": "💼"
        },
        {
            "type": "biodata",
            "name": "Biodata/Profile",
            "description": "Marriage or dating profiles",
            "icon": "❤️"
        },
        {
            "type": "product",
            "name": "Product Listing",
            "description": "Product descriptions and specifications",
            "icon": "🛍️"
        },
        {
            "type": "real_estate",
            "name": "Real Estate",
            "description": "Property listings and details",
            "icon": "🏠"
        },
        {
            "type": "education",
            "name": "Educational Institution",
            "description": "College, course, or program information",
            "icon": "🎓"
        },
        {
            "type": "other",
            "name": "Other",
            "description": "General documents",
            "icon": "📋"
        }
    ]
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.upload_service = UploadService(db)
        self.content_detector = ContentDetector()
        self.attribute_extractor = AttributeExtractor()
        self.comparison_suggester = ComparisonSuggester()
    
    async def analyze_document(
        self,
        document_id: str,
        user_id: str
    ) -> Dict:
        """Analyze document to detect type and extract fields"""
        
        # Get document
        document = await self.upload_service.get_document(document_id, user_id)
        
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Get content
        content = document.content or ""
        
        if not content:
            raise HTTPException(
                status_code=400,
                detail="Document has no extractable content"
            )
        
        # Detect document type
        detection_result = await self.content_detector.detect(content)
        
        # Extract attributes based on detected type
        extraction_result = await self.attribute_extractor.extract(
            text=content,
            document_type=detection_result["type"]
        )
        
        # Get comparison suggestions
        suggestion_result = await self.comparison_suggester.suggest(
            detected_type=detection_result["type"],
            extracted_fields=extraction_result["fields"]
        )
        
        # Update document with detection results
        document.detected_type = detection_result["type"]
        document.detection_confidence = detection_result["confidence"]
        document.extracted_fields = extraction_result["fields"]
        document.status = 'analyzed'
        
        await self.db.commit()
        await self.db.refresh(document)
        
        return {
            "document_id": str(document.id),
            "detection": {
                "type": detection_result["type"],
                "confidence": detection_result["confidence"],
                "confidence_level": detection_result["confidence_level"],
                "extracted_fields": extraction_result["fields"],
                "reasoning": detection_result["reasoning"],
                "suggestions": detection_result["suggestions"]
            },
            "primary_suggestion": {
                "type": suggestion_result["primary"]["type"],
                "description": suggestion_result["primary"]["description"],
                "icon": suggestion_result["primary"]["icon"],
                "confidence": suggestion_result["primary"]["confidence"]
            },
            "alternative_suggestions": [
                {
                    "type": alt["type"],
                    "description": alt["description"],
                    "icon": alt["icon"],
                    "confidence": alt["confidence"]
                }
                for alt in suggestion_result["alternatives"]
            ],
            "allow_custom": suggestion_result["allow_custom"]
        }
    
    async def generate_suggestions(
        self,
        document_id: str,
        user_id: str,
        detected_type: Optional[str] = None
    ) -> Dict:
        """Generate comparison suggestions for a document"""
        
        # Get document
        document = await self.upload_service.get_document(document_id, user_id)
        
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Use provided type or document's detected type
        doc_type = detected_type or document.detected_type
        
        if not doc_type:
            raise HTTPException(
                status_code=400,
                detail="Document type not detected. Please analyze document first."
            )
        
        # Get extracted fields
        extracted_fields = document.extracted_fields or {}
        
        # Generate suggestions
        suggestion_result = await self.comparison_suggester.suggest(
            detected_type=doc_type,
            extracted_fields=extracted_fields
        )
        
        return {
            "document_id": str(document.id),
            "primary": {
                "type": suggestion_result["primary"]["type"],
                "description": suggestion_result["primary"]["description"],
                "icon": suggestion_result["primary"]["icon"],
                "confidence": suggestion_result["primary"]["confidence"]
            },
            "alternatives": [
                {
                    "type": alt["type"],
                    "description": alt["description"],
                    "icon": alt["icon"],
                    "confidence": alt["confidence"]
                }
                for alt in suggestion_result["alternatives"]
            ],
            "reasoning": suggestion_result["reasoning"],
            "allow_custom": suggestion_result["allow_custom"]
        }
    
    async def correct_detection(
        self,
        document_id: str,
        user_id: str,
        corrected_type: str,
        corrected_fields: Optional[Dict] = None
    ) -> Document:
        """Correct document detection"""
        
        # Validate type
        valid_types = [t["type"] for t in self.SUPPORTED_TYPES]
        if corrected_type not in valid_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid type. Must be one of: {', '.join(valid_types)}"
            )
        
        # Get document
        document = await self.upload_service.get_document(document_id, user_id)
        
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # If fields provided, use them; otherwise re-extract
        if corrected_fields:
            extracted_fields = corrected_fields
        else:
            # Re-extract with corrected type
            content = document.content or ""
            extraction_result = self.attribute_extractor.extract(
                text=content,
                document_type=corrected_type
            )
            extracted_fields = extraction_result["fields"]
        
        # Update document
        document.detected_type = corrected_type
        document.detection_confidence = 1.0  # User confirmed
        document.extracted_fields = extracted_fields
        document.status = 'corrected'
        
        await self.db.commit()
        await self.db.refresh(document)
        
        return document
    
    def get_supported_types(self) -> List[Dict]:
        """Get list of supported document types"""
        return self.SUPPORTED_TYPES
