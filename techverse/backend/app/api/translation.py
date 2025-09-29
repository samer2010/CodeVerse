
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect, status
from sqlalchemy.orm import Session
from typing import List, Optional
import json
import uuid
import time
from datetime import datetime

from ..database import get_db
from ..models.translation import (
    TranslationEngine, Language, TranslationRequest, VoiceTranslationRequest,
    TranslationMemory, SpecializedVocabulary, RealTimeTranslationSession,
    RealTimeTranslationMessage, User
)
from ..schemas.translation import (
    TranslationRequestCreate, TranslationResponse, VoiceTranslationRequestCreate,
    VoiceTranslationResponse, TranslationMemoryCreate, SpecializedVocabularyCreate,
    RealTimeTranslationSessionCreate, RealTimeMessage, BatchTranslationRequest,
    BatchTranslationResponse, LanguageDetectionRequest, LanguageDetectionResponse,
    TranslationQualityAssessment, SupportedLanguagesResponse, TranslationStatistics,
    WebSocketTranslationMessage, WebSocketTranslationResponse
)
from ..services.translation_service import TranslationService
from ..auth import get_current_user

router = APIRouter(prefix="/translation", tags=["translation"])

# Initialize translation service
translation_service = TranslationService()

@router.post("/translate", response_model=TranslationResponse)
async def translate_text(
    request: TranslationRequestCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Translate text from one language to another
    """
    try:
        # Validate languages
        source_lang = db.query(Language).filter(Language.code == request.source_language).first()
        target_lang = db.query(Language).filter(Language.code == request.target_language).first()
        
        if not source_lang or not target_lang:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid language codes provided"
            )
        
        # Choose translation engine
        engine = None
        if request.engine_id:
            engine = db.query(TranslationEngine).filter(
                TranslationEngine.id == request.engine_id,
                TranslationEngine.is_active == True
            ).first()
        
        if not engine:
            # Select best available engine for the language pair
            engine = translation_service.select_best_engine(
                request.source_language, request.target_language, db
            )
        
        if not engine:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="No translation engine available for this language pair"
            )
        
        # Perform translation
        start_time = time.time()
        result = await translation_service.translate_text(
            request.original_text,
            request.source_language,
            request.target_language,
            engine,
            request.context,
            request.domain
        )
        processing_time_ms = int((time.time() - start_time) * 1000)
        
        # Save translation request
        translation_request = TranslationRequest(
            user_id=current_user.id if current_user else None,
            engine_id=engine.id,
            source_language=request.source_language,
            target_language=request.target_language,
            original_text=request.original_text,
            translated_text=result.translated_text,
            confidence_score=result.confidence_score,
            character_count=len(request.original_text),
            processing_time_ms=processing_time_ms,
            context=request.context,
            domain=request.domain,
            status="completed"
        )
        db.add(translation_request)
        db.commit()
        db.refresh(translation_request)
        
        # Update translation memory
        translation_service.update_translation_memory(
            db, current_user, request.source_language, request.target_language,
            request.original_text, result.translated_text, request.domain,
            result.confidence_score
        )
        
        return TranslationResponse(
            request_id=translation_request.id,
            original_text=request.original_text,
            translated_text=result.translated_text,
            source_language=request.source_language,
            target_language=request.target_language,
            confidence_score=result.confidence_score,
            processing_time_ms=processing_time_ms,
            alternatives=result.alternatives
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Translation failed: {str(e)}"
        )

@router.post("/translate/voice", response_model=VoiceTranslationResponse)
async def translate_voice(
    request: VoiceTranslationRequestCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Translate voice/audio from one language to another
    """
    try:
        # Validate languages
        source_lang = db.query(Language).filter(Language.code == request.source_language).first()
        target_lang = db.query(Language).filter(Language.code == request.target_language).first()
        
        if not source_lang or not target_lang:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid language codes provided"
            )
        
        # Choose translation engine
        engine = None
        if request.engine_id:
            engine = db.query(TranslationEngine).filter(
                TranslationEngine.id == request.engine_id,
                TranslationEngine.is_active == True
            ).first()
        
        if not engine:
            engine = translation_service.select_best_engine(
                request.source_language, request.target_language, db
            )
        
        if not engine:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="No translation engine available for this language pair"
            )
        
        # Perform voice translation
        start_time = time.time()
        result = await translation_service.translate_voice(
            request.audio_data,
            request.audio_url,
            request.source_language,
            request.target_language,
            engine
        )
        processing_time_ms = int((time.time() - start_time) * 1000)
        
        # Save voice translation request
        voice_request = VoiceTranslationRequest(
            user_id=current_user.id if current_user else None,
            engine_id=engine.id,
            source_language=request.source_language,
            target_language=request.target_language,
            audio_file_path=result.audio_file_path,
            audio_duration_seconds=result.audio_duration,
            original_text=result.original_text,
            translated_text=result.translated_text,
            translated_audio_path=result.translated_audio_path,
            confidence_score=result.confidence_score,
            processing_time_ms=processing_time_ms,
            status="completed"
        )
        db.add(voice_request)
        db.commit()
        db.refresh(voice_request)
        
        return VoiceTranslationResponse(
            request_id=voice_request.id,
            original_text=result.original_text,
            translated_text=result.translated_text,
            translated_audio_url=result.translated_audio_url,
            source_language=request.source_language,
            target_language=request.target_language,
            confidence_score=result.confidence_score,
            processing_time_ms=processing_time_ms
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Voice translation failed: {str(e)}"
        )

@router.post("/translate/batch", response_model=BatchTranslationResponse)
async def batch_translate(
    batch_request: BatchTranslationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Translate multiple texts in a single request
    """
    try:
        results = []
        total_processing_time = 0
        
        for req in batch_request.requests:
            # Validate languages
            source_lang = db.query(Language).filter(Language.code == req.source_language).first()
            target_lang = db.query(Language).filter(Language.code == req.target_language).first()
            
            if not source_lang or not target_lang:
                results.append({
                    "error": f"Invalid language pair: {req.source_language} -> {req.target_language}"
                })
                continue
            
            # Choose engine
            engine = None
            if batch_request.engine_id:
                engine = db.query(TranslationEngine).filter(
                    TranslationEngine.id == batch_request.engine_id,
                    TranslationEngine.is_active == True
                ).first()
            
            if not engine:
                engine = translation_service.select_best_engine(
                    req.source_language, req.target_language, db
                )
            
            if not engine:
                results.append({
                    "error": f"No engine available for {req.source_language} -> {req.target_language}"
                })
                continue
            
            # Perform translation
            start_time = time.time()
            result = await translation_service.translate_text(
                req.original_text,
                req.source_language,
                req.target_language,
                engine,
                req.context,
                req.domain
            )
            processing_time_ms = int((time.time() - start_time) * 1000)
            total_processing_time += processing_time_ms
            
            # Save to database
            translation_request = TranslationRequest(
                user_id=current_user.id if current_user else None,
                engine_id=engine.id,
                source_language=req.source_language,
                target_language=req.target_language,
                original_text=req.original_text,
                translated_text=result.translated_text,
                confidence_score=result.confidence_score,
                character_count=len(req.original_text),
                processing_time_ms=processing_time_ms,
                context=req.context,
                domain=req.domain,
                status="completed"
            )
            db.add(translation_request)
            
            results.append(TranslationResponse(
                request_id=0,  # Will be updated after commit
                original_text=req.original_text,
                translated_text=result.translated_text,
                source_language=req.source_language,
                target_language=req.target_language,
                confidence_score=result.confidence_score,
                processing_time_ms=processing_time_ms,
                alternatives=result.alternatives
            ))
        
        db.commit()
        
        # Update request IDs
        for i, result in enumerate(results):
            if hasattr(result, 'request_id'):
                result.request_id = i + 1  # Simple sequential ID for batch
        
        avg_confidence = sum(r.confidence_score for r in results if hasattr(r, 'confidence_score')) / len(results)
        
        return BatchTranslationResponse(
            results=results,
            total_processing_time_ms=total_processing_time,
            average_confidence_score=avg_confidence
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Batch translation failed: {str(e)}"
        )

@router.post("/detect-language", response_model=LanguageDetectionResponse)
async def detect_language(
    request: LanguageDetectionRequest,
    db: Session = Depends(get_db)
):
    """
    Detect the language of a given text
    """
    try:
        result = await translation_service.detect_language(request.text)
        return LanguageDetectionResponse(
            detected_language=result.detected_language,
            confidence_score=result.confidence_score,
            alternatives=result.alternatives
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Language detection failed: {str(e)}"
        )

@router.get("/languages", response_model=SupportedLanguagesResponse)
async def get_supported_languages(
    db: Session = Depends(get_db)
):
    """
    Get list of all supported languages
    """
    languages = db.query(Language).filter(Language.is_active == True).all()
    return SupportedLanguagesResponse(
        languages=languages,
        total_count=len(languages)
    )

@router.get("/engines", response_model=List[TranslationEngine])
async def get_translation_engines(
    db: Session = Depends(get_db)
):
    """
    Get list of all available translation engines
    """
    return db.query(TranslationEngine).filter(TranslationEngine.is_active == True).all()

@router.post("/realtime/session", response_model=RealTimeTranslationSession)
async def create_realtime_session(
    session_data: RealTimeTranslationSessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new real-time translation session
    """
    session = RealTimeTranslationSession(
        session_id=str(uuid.uuid4()),
        user1_id=current_user.id,
        user2_id=session_data.user2_id,
        user1_language=session_data.user1_language,
        user2_language=session_data.user2_language,
        is_active=True,
        start_time=datetime.utcnow()
    )
    
    db.add(session)
    db.commit()
    db.refresh(session)
    
    return session

@router.websocket("/realtime/{session_id}")
async def websocket_realtime_translation(
    websocket: WebSocket,
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    WebSocket endpoint for real-time translation
    """
    await websocket.accept()
    
    try:
        session = db.query(RealTimeTranslationSession).filter(
            RealTimeTranslationSession.session_id == session_id
        ).first()
        
        if not session:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Process translation request
            if message_data.get("type") == "translate":
                result = await translation_service.translate_text(
                    message_data["text"],
                    message_data["source_language"],
                    message_data["target_language"]
                )
                
                # Save message to database
                message = RealTimeTranslationMessage(
                    session_id=session.id,
                    sender_id=message_data.get("user_id"),
                    original_text=message_data["text"],
                    translated_text=result.translated_text,
                    source_language=message_data["source_language"],
                    target_language=message_data["target_language"],
                    confidence_score=result.confidence_score,
                    processing_time_ms=result.processing_time_ms,
                    timestamp=datetime.utcnow()
                )
                db.add(message)
                db.commit()
                
                # Send response
                response = WebSocketTranslationResponse(
                    type="response",
                    session_id=session_id,
                    message_id=message_data.get("message_id", ""),
                    original_text=message_data["text"],
                    translated_text=result.translated_text,
                    confidence_score=result.confidence_score,
                    processing_time_ms=result.processing_time_ms,
                    timestamp=datetime.utcnow()
                )
                
                await websocket.send_text(response.json())
                
            elif message_data.get("type") == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
                
    except WebSocketDisconnect:
        # Update session status
        session.is_active = False
        session.end_time = datetime.utcnow()
        db.commit()
    except Exception as e:
        await websocket.send_text(json.dumps({
            "type": "error",
            "error": str(e)
        }))

@router.get("/statistics", response_model=TranslationStatistics)
async def get_translation_statistics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get translation usage statistics
    """
    # This would typically involve more complex queries
    # Simplified version for demonstration
    
    total_requests = db.query(TranslationRequest).count()
    total_characters = db.query(TranslationRequest.character_count).scalar() or 0
    
    # Get average processing time
    avg_time = db.query(TranslationRequest.processing_time_ms).filter(
        TranslationRequest.processing_time_ms.isnot(None)
    ).scalar() or 0
    
    # Calculate success rate (simplified)
    success_count = db.query(TranslationRequest).filter(
        TranslationRequest.status == "completed"
    ).count()
    success_rate = (success_count / total_requests) * 100 if total_requests > 0 else 0
    
    return TranslationStatistics(
        total_requests=total_requests,
        total_characters=total_characters,
        average_processing_time_ms=avg_time,
        success_rate=success_rate,
        most_used_language_pairs=[],
        domain_usage={}
    )

@router.post("/quality/assess")
async def assess_translation_quality(
    assessment: TranslationQualityAssessment,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Submit quality assessment for a translation
    """
    # In a real implementation, this would update quality metrics
    # and potentially retrain models based on feedback
    
    return {"message": "Quality assessment received", "assessment_id": assessment.request_id}

# Additional utility endpoints
@router.get("/memory", response_model=List[TranslationMemory])
async def get_translation_memory(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's translation memory
    """
    return db.query(TranslationMemory).filter(
        TranslationMemory.user_id == current_user.id
    ).all()

@router.post("/memory")
async def add_to_translation_memory(
    memory: TranslationMemoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Add a translation to user's memory
    """
    translation_memory = TranslationMemory(
        user_id=current_user.id,
        source_language=memory.source_language,
        target_language=memory.target_language,
        source_text=memory.source_text,
        target_text=memory.target_text,
        domain=memory.domain,
        confidence_score=memory.confidence_score
    )
    
    db.add(translation_memory)
    db.commit()
    db.refresh(translation_memory)
    
    return translation_memory

@router.get("/vocabulary/{domain}", response_model=List[SpecializedVocabulary])
async def get_specialized_vocabulary(
    domain: str,
    source_language: Optional[str] = None,
    target_language: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get specialized vocabulary for a specific domain
    """
    query = db.query(SpecializedVocabulary).filter(
        SpecializedVocabulary.domain == domain,
        SpecializedVocabulary.is_approved == True
    )
    
    if source_language:
        query = query.filter(SpecializedVocabulary.source_language == source_language)
    
    if target_language:
        query = query.filter(SpecializedVocabulary.target_language == target_language)
    
    return query.all()

@router.post("/vocabulary")
async def add_specialized_vocabulary(
    vocabulary: SpecializedVocabularyCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Add a new term to specialized vocabulary
    """
    specialized_vocab = SpecializedVocabulary(
        domain=vocabulary.domain,
        source_language=vocabulary.source_language,
        target_language=vocabulary.target_language,
        source_term=vocabulary.source_term,
        target_term=vocabulary.target_term,
        description=vocabulary.description,
        category=vocabulary.category,
        usage_example=vocabulary.usage_example,
        created_by=current_user.id
    )
    
    db.add(specialized_vocab)
    db.commit()
    db.refresh(specialized_vocab)
    
    return specialized_vocab