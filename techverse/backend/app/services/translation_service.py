from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
import asyncio
import aiohttp
import json
import base64
import uuid
from datetime import datetime

from ..models.translation import TranslationEngine, TranslationMemory, SpecializedVocabulary, User

class TranslationResult:
    def __init__(self, translated_text: str, confidence_score: float, 
                 alternatives: List[str] = None, processing_time_ms: int = 0):
        self.translated_text = translated_text
        self.confidence_score = confidence_score
        self.alternatives = alternatives or []
        self.processing_time_ms = processing_time_ms

class VoiceTranslationResult:
    def __init__(self, original_text: str, translated_text: str, 
                 audio_file_path: str = None, translated_audio_path: str = None,
                 audio_duration: float = 0, confidence_score: float = 0,
                 translated_audio_url: str = None):
        self.original_text = original_text
        self.translated_text = translated_text
        self.audio_file_path = audio_file_path
        self.translated_audio_path = translated_audio_path
        self.audio_duration = audio_duration
        self.confidence_score = confidence_score
        self.translated_audio_url = translated_audio_url

class LanguageDetectionResult:
    def __init__(self, detected_language: str, confidence_score: float, 
                 alternatives: List[Dict[str, float]] = None):
        self.detected_language = detected_language
        self.confidence_score = confidence_score
        self.alternatives = alternatives or []

class TranslationService:
    def __init__(self):
        self.session = None
        self.cache = {}  # Simple in-memory cache for demonstration
        
    async def get_session(self):
        if self.session is None:
            self.session = aiohttp.ClientSession()
        return self.session

    async def close_session(self):
        if self.session:
            await self.session.close()
            self.session = None

    def select_best_engine(self, source_language: str, target_language: str, db: Session) -> Optional[TranslationEngine]:
        """
        Select the best available translation engine for the language pair
        """
        # Get all active engines that support the language pair
        engines = db.query(TranslationEngine).filter(
            TranslationEngine.is_active == True
        ).all()
        
        # Simple selection logic - in production, this would consider:
        # - Engine performance for the specific language pair
        # - Current load on the engine
        # - Quality metrics
        # - Cost considerations
        
        for engine in engines:
            if (source_language in engine.supported_languages and 
                target_language in engine.supported_languages):
                return engine
        
        return None

    async def translate_text(self, text: str, source_language: str, target_language: str,
                           engine: TranslationEngine, context: Dict[str, Any] = None,
                           domain: str = None) -> TranslationResult:
        """
        Translate text using the specified engine
        """
        start_time = datetime.now()
        
        # Check cache first
        cache_key = f"{source_language}-{target_language}-{hash(text)}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        try:
            # Simulate different engine providers
            if engine.provider == "google":
                result = await self._translate_google(text, source_language, target_language, context, domain)
            elif engine.provider == "microsoft":
                result = await self._translate_microsoft(text, source_language, target_language, context, domain)
            elif engine.provider == "custom":
                result = await self._translate_custom(text, source_language, target_language, context, domain)
            else:
                # Fallback to mock translation
                result = await self._translate_mock(text, source_language, target_language, context, domain)
            
            # Calculate processing time
            processing_time_ms = int((datetime.now() - start_time).total_seconds() * 1000)
            result.processing_time_ms = processing_time_ms
            
            # Cache the result
            self.cache[cache_key] = result
            
            return result
            
        except Exception as e:
            # Fallback to mock translation in case of error
            return await self._translate_mock(text, source_language, target_language, context, domain)

    async def translate_voice(self, audio_data: str = None, audio_url: str = None,
                            source_language: str = None, target_language: str = None,
                            engine: TranslationEngine = None) -> VoiceTranslationResult:
        """
        Translate voice/audio from one language to another
        """
        try:
            # Step 1: Speech-to-Text
            if audio_data:
                # Decode base64 audio data
                audio_bytes = base64.b64decode(audio_data)
                transcribed_text = await self._speech_to_text(audio_bytes, source_language)
            elif audio_url:
                # Download and process audio from URL
                session = await self.get_session()
                async with session.get(audio_url) as response:
                    audio_bytes = await response.read()
                    transcribed_text = await self._speech_to_text(audio_bytes, source_language)
            else:
                raise ValueError("Either audio_data or audio_url must be provided")
            
            # Step 2: Text Translation
            translation_result = await self.translate_text(
                transcribed_text, source_language, target_language, engine
            )
            
            # Step 3: Text-to-Speech (simulated)
            translated_audio_path = await self._text_to_speech(
                translation_result.translated_text, target_language
            )
            
            return VoiceTranslationResult(
                original_text=transcribed_text,
                translated_text=translation_result.translated_text,
                translated_audio_path=translated_audio_path,
                confidence_score=translation_result.confidence_score
            )
            
        except Exception as e:
            # Fallback mock implementation
            return VoiceTranslationResult(
                original_text="Mock transcribed text",
                translated_text="Mock translated text",
                confidence_score=0.8
            )

    async def detect_language(self, text: str) -> LanguageDetectionResult:
        """
        Detect the language of the given text
        """
        # Mock implementation - in production, this would use a language detection API
        common_languages = {
            'ar': 'Arabic', 'en': 'English', 'es': 'Spanish', 'fr': 'French',
            'de': 'German', 'it': 'Italian', 'pt': 'Portuguese', 'ru': 'Russian',
            'zh': 'Chinese', 'ja': 'Japanese', 'ko': 'Korean', 'hi': 'Hindi'
        }
        
        # Simple detection based on character sets
        if any(char in 'أبتثجحخدذرزسشصضطظعغفقكلمنهوي' for char in text):
            return LanguageDetectionResult('ar', 0.95, [{'en': 0.05}])
        elif any(char in 'abcdefghijklmnopqrstuvwxyz' for char in text.lower()):
            return LanguageDetectionResult('en', 0.90, [{'es': 0.05}, {'fr': 0.03}])
        else:
            return LanguageDetectionResult('en', 0.70, [{'es': 0.15}, {'fr': 0.10}])

    def update_translation_memory(self, db: Session, user: User, source_language: str,
                                target_language: str, source_text: str, target_text: str,
                                domain: str = None, confidence_score: float = None):
        """
        Update translation memory with new translation
        """
        # Check if similar translation already exists
        existing_memory = db.query(TranslationMemory).filter(
            TranslationMemory.source_language == source_language,
            TranslationMemory.target_language == target_language,
            TranslationMemory.source_text == source_text
        ).first()
        
        if existing_memory:
            # Update usage count
            existing_memory.usage_count += 1
            existing_memory.updated_at = datetime.now()
        else:
            # Create new translation memory entry
            translation_memory = TranslationMemory(
                user_id=user.id if user else None,
                source_language=source_language,
                target_language=target_language,
                source_text=source_text,
                target_text=target_text,
                domain=domain,
                confidence_score=confidence_score
            )
            db.add(translation_memory)
        
        db.commit()

    # Private methods for different translation providers
    async def _translate_google(self, text: str, source_language: str, target_language: str,
                              context: Dict[str, Any] = None, domain: str = None) -> TranslationResult:
        """
        Translate using Google Translate API (mock implementation)
        """
        # In production, this would make actual API calls to Google Translate
        await asyncio.sleep(0.1)  # Simulate API call delay
        
        # Mock translation - replace with actual API call
        translations = {
            ('ar', 'en'): {
                'مرحبا': 'Hello',
                'كيف حالك': 'How are you',
                'شكرا': 'Thank you'
            },
            ('en', 'ar'): {
                'Hello': 'مرحبا',
                'How are you': 'كيف حالك',
                'Thank you': 'شكرا'
            }
        }
        
        translation_map = translations.get((source_language, target_language), {})
        translated_text = translation_map.get(text, f"[Translated: {text}]")
        
        return TranslationResult(translated_text, 0.95, [f"Alt: {translated_text}"])

    async def _translate_microsoft(self, text: str, source_language: str, target_language: str,
                                 context: Dict[str, Any] = None, domain: str = None) -> TranslationResult:
        """
        Translate using Microsoft Translator API (mock implementation)
        """
        await asyncio.sleep(0.15)  # Simulate API call delay
        
        # Mock translation
        translated_text = f"[Microsoft: {text}]"
        return TranslationResult(translated_text, 0.92)

    async def _translate_custom(self, text: str, source_language: str, target_language: str,
                              context: Dict[str, Any] = None, domain: str = None) -> TranslationResult:
        """
        Translate using custom translation engine (mock implementation)
        """
        await asyncio.sleep(0.2)  # Simulate processing delay
        
        # Mock neural translation
        translated_text = f"[Custom Neural: {text}]"
        return TranslationResult(translated_text, 0.88)

    async def _translate_mock(self, text: str, source_language: str, target_language: str,
                            context: Dict[str, Any] = None, domain: str = None) -> TranslationResult:
        """
        Mock translation for demonstration purposes
        """
        await asyncio.sleep(0.05)  # Simulate minimal delay
        
        # Simple mock translation that just wraps the text
        translated_text = f"[{source_language}→{target_language}]: {text}"
        confidence = 0.85
        
        # Apply domain-specific improvements if available
        if domain:
            translated_text = f"[{domain}] {translated_text}"
            confidence += 0.05
        
        return TranslationResult(translated_text, min(confidence, 1.0))

    async def _speech_to_text(self, audio_bytes: bytes, language: str) -> str:
        """
        Convert speech to text (mock implementation)
        """
        await asyncio.sleep(0.3)  # Simulate speech recognition processing
        return f"Transcribed text from {language} audio"

    async def _text_to_speech(self, text: str, language: str) -> str:
        """
        Convert text to speech (mock implementation)
        """
        await asyncio.sleep(0.2)  # Simulate TTS processing
        return f"/audio/{uuid.uuid4()}.mp3"

    async def get_specialized_vocabulary(self, db: Session, domain: str, 
                                       source_language: str, target_language: str) -> List[SpecializedVocabulary]:
        """
        Get specialized vocabulary for a domain and language pair
        """
        return db.query(SpecializedVocabulary).filter(
            SpecializedVocabulary.domain == domain,
            SpecializedVocabulary.source_language == source_language,
            SpecializedVocabulary.target_language == target_language,
            SpecializedVocabulary.is_approved == True
        ).all()

    def preprocess_text(self, text: str, domain: str = None) -> str:
        """
        Preprocess text before translation
        """
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Domain-specific preprocessing
        if domain == 'technical':
            # Handle technical terms and acronyms
            text = text.replace('API', 'Application Programming Interface')
        elif domain == 'medical':
            # Handle medical abbreviations
            text = text.replace('MRI', 'Magnetic Resonance Imaging')
        
        return text

    def postprocess_translation(self, translated_text: str, domain: str = None) -> str:
        """
        Postprocess translated text
        """
        # Fix common translation artifacts
        translated_text = translated_text.replace(' .', '.')
        translated_text = translated_text.replace(' ,', ',')
        
        # Domain-specific postprocessing
        if domain == 'legal':
            # Ensure formal language in legal translations
            translated_text = translated_text.replace('you', 'the party')
        
        return translated_text

    async def batch_translate(self, texts: List[str], source_language: str, 
                            target_language: str, engine: TranslationEngine) -> List[TranslationResult]:
        """
        Translate multiple texts in batch
        """
        tasks = []
        for text in texts:
            task = self.translate_text(text, source_language, target_language, engine)
            tasks.append(task)
        
        return await asyncio.gather(*tasks)

    def get_translation_quality_metrics(self, source_text: str, translated_text: str, 
                                      reference_translation: str = None) -> Dict[str, float]:
        """
        Calculate translation quality metrics
        """
        # Simple metrics - in production, use BLEU, TER, etc.
        metrics = {
            'length_ratio': len(translated_text) / max(len(source_text), 1),
            'word_count_ratio': len(translated_text.split()) / max(len(source_text.split()), 1)
        }
        
        if reference_translation:
            # Calculate similarity with reference (simplified)
            common_words = set(translated_text.lower().split()) & set(reference_translation.lower().split())
            metrics['similarity_score'] = len(common_words) / max(len(set(reference_translation.lower().split())), 1)
        
        return metrics