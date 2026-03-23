"""
VIDEO FORENSICS MODULE
Part of Veritaxis OSINT Stack - Tier 2 Module

STRATEGIC PURPOSE:
Advanced video intelligence gathering and forensic analysis for crisis actor detection,
deepfake identification, mass atrocity documentation, and body camera investigation.

OPERATIONAL APPLICATIONS:
1. FALSE FLAG INVESTIGATION: Crisis actor detection, staged event identification, deepfake analysis
2. DEMOCIDE PREDICTION: Mass execution videos, ethnic cleansing documentation, atrocity verification
3. POLICE LEGITIMACY: Body camera analysis, use-of-force investigation, officer-involved shooting forensics
4. HUMANITARIAN LAW WEAPONIZATION: War crime evidence, civilian targeting documentation
5. PARTISAN RADICALIZATION: Propaganda video analysis, recruitment content, violent extremism

INTEGRATION POINTS:
- Username Enumeration: YouTube channel ownership, video uploader identity
- Dark Web Investigation: Execution videos, illegal content trafficking
- Email Investigation: Video sharing patterns, coordination via email
- Breach Data Analysis: Leaked videos from platform breaches

CAPABILITIES:
1. YouTube Intelligence: Channel analysis, upload patterns, subscriber networks, comment sentiment
2. Frame Extraction: Key frame identification, facial detection, object recognition
3. Deepfake Detection: AI manipulation indicators, temporal inconsistencies, artifact analysis
4. Video Metadata: EXIF extraction, geolocation, camera fingerprinting, timestamp validation
5. Live Stream Recording: Real-time capture, archive creation, stream monitoring
6. Crisis Actor Detection: Repeated appearances across incidents, professional actor identification
7. Body Camera Forensics: Timestamp verification, audio analysis, evidence tampering detection
8. Mass Atrocity Documentation: Execution video analysis, victim counting, perpetrator identification

DATA SOURCES (Simulated):
- YouTube Data API (channel info, video metadata, comments)
- Video fingerprinting databases (reverse video search)
- Deepfake detection models (FaceForensics++, Deepfake Detection Challenge)
- EXIF metadata extractors (ExifTool simulation)
- Facial recognition databases (cross-incident actor matching)

SIMULATION NOTE:
This module simulates video analysis for testing/demonstration. Production deployment
requires integration with computer vision models, YouTube API keys, and frame analysis tools.

Author: Veritaxis OSINT Team
Version: 1.0
Date: 2025-11-06
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set, Tuple
from enum import Enum
from datetime import datetime, timedelta
import re
import hashlib


class VideoSource(Enum):
    """Video platform or source"""
    YOUTUBE = "youtube"
    FACEBOOK = "facebook"
    TWITTER = "twitter"
    TELEGRAM = "telegram"
    TIKTOK = "tiktok"
    RUMBLE = "rumble"
    BITCHUTE = "bitchute"
    DARK_WEB = "dark_web"
    BODY_CAMERA = "body_camera"
    CCTV = "cctv"
    LIVESTREAM = "livestream"
    UNKNOWN = "unknown"


class VideoCategory(Enum):
    """Content category for operational classification"""
    CRISIS_EVENT = "crisis_event"  # Shooting, bombing, disaster
    PROTEST = "protest"
    POLICE_ENCOUNTER = "police_encounter"
    ATROCITY = "atrocity"  # Mass execution, ethnic cleansing
    PROPAGANDA = "propaganda"
    RECRUITMENT = "recruitment"  # Extremist recruitment
    TUTORIAL = "tutorial"  # Weapons, tactics
    NEWS = "news"
    ENTERTAINMENT = "entertainment"
    SURVEILLANCE = "surveillance"
    UNKNOWN = "unknown"


class DeepfakeIndicator(Enum):
    """Indicators of AI-manipulated video"""
    FACIAL_ARTIFACTS = "facial_artifacts"  # Blurring, distortion around face
    TEMPORAL_INCONSISTENCY = "temporal_inconsistency"  # Frame-to-frame anomalies
    LIGHTING_MISMATCH = "lighting_mismatch"  # Inconsistent shadows/lighting
    AUDIO_DESYNC = "audio_desync"  # Lip-sync misalignment
    EDGE_BLURRING = "edge_blurring"  # Blurred boundaries around face
    UNNATURAL_BLINKING = "unnatural_blinking"  # Too frequent or absent
    RESOLUTION_ANOMALY = "resolution_anomaly"  # Face higher res than background


class CrisisActorIndicator(Enum):
    """Indicators suggesting professional crisis actor"""
    MULTIPLE_INCIDENTS = "multiple_incidents"  # Appears in 2+ unrelated events
    PROFESSIONAL_ACTING = "professional_acting"  # IMDB profile, acting credits
    SCRIPTED_DIALOGUE = "scripted_dialogue"  # Rehearsed lines, teleprompter reading
    INCONSISTENT_INJURY = "inconsistent_injury"  # Injury severity changes between scenes
    MAKEUP_ARTIFACTS = "makeup_artifacts"  # Fake blood, prosthetics visible
    COORDINATED_APPEARANCE = "coordinated_appearance"  # Same actors across events


@dataclass
class VideoMetadata:
    """Video metadata extracted from file or platform"""
    title: str = ""
    description: str = ""
    upload_date: Optional[datetime] = None
    duration_seconds: int = 0
    resolution: str = ""  # 1080p, 720p, 4K
    fps: int = 30
    codec: str = ""
    filesize_mb: float = 0.0
    geolocation: Optional[Dict] = None  # lat, lon from EXIF
    camera_model: str = ""
    camera_serial: str = ""
    software: str = ""  # Editing software used
    uploader: str = ""
    platform: VideoSource = VideoSource.UNKNOWN
    url: str = ""
    view_count: int = 0
    like_count: int = 0
    comment_count: int = 0
    tags: List[str] = field(default_factory=list)


@dataclass
class FaceDetection:
    """Detected face in video frame"""
    frame_number: int
    timestamp_ms: int
    bounding_box: Tuple[int, int, int, int]  # x, y, width, height
    confidence: float
    face_id: str  # Hash for tracking same person across frames
    emotion: str = "neutral"  # Detected emotion
    age_estimate: int = 0
    gender: str = "unknown"


@dataclass
class DeepfakeAnalysis:
    """Deepfake detection analysis results"""
    is_deepfake: bool = False
    confidence: float = 0.0
    indicators: List[DeepfakeIndicator] = field(default_factory=list)
    manipulated_frames: List[int] = field(default_factory=list)
    analysis_method: str = "multi_model_ensemble"
    details: Dict = field(default_factory=dict)


@dataclass
class CrisisActorProfile:
    """Profile of potential crisis actor"""
    face_id: str
    name: Optional[str] = None
    incident_appearances: List[Dict] = field(default_factory=list)  # List of incidents appeared in
    acting_credits: List[str] = field(default_factory=list)  # IMDB, professional work
    indicators: List[CrisisActorIndicator] = field(default_factory=list)
    confidence: float = 0.0
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None


@dataclass
class YouTubeChannel:
    """YouTube channel intelligence"""
    channel_id: str
    channel_name: str
    subscriber_count: int = 0
    video_count: int = 0
    total_views: int = 0
    creation_date: Optional[datetime] = None
    description: str = ""
    upload_frequency: str = "unknown"  # daily, weekly, sporadic
    content_themes: List[str] = field(default_factory=list)
    extremist_indicators: List[str] = field(default_factory=list)
    network_connections: List[str] = field(default_factory=list)  # Related channels


@dataclass
class VideoIntelligence:
    """Comprehensive video intelligence report"""
    video_id: str
    metadata: VideoMetadata
    category: VideoCategory = VideoCategory.UNKNOWN
    faces_detected: List[FaceDetection] = field(default_factory=list)
    deepfake_analysis: Optional[DeepfakeAnalysis] = None
    crisis_actors: List[CrisisActorProfile] = field(default_factory=list)
    youtube_channel: Optional[YouTubeChannel] = None
    key_frames: List[int] = field(default_factory=list)  # Frame numbers
    transcription: str = ""
    sentiment_analysis: Dict = field(default_factory=dict)
    threat_indicators: List[str] = field(default_factory=list)
    operational_assessment: str = ""
    risk_level: str = "LOW"


class VideoForensicsAnalyzer:
    """Main video forensics and intelligence system"""
    
    def __init__(self):
        self.crisis_actor_database = self._initialize_actor_db()
        self.deepfake_model_signatures = self._initialize_deepfake_db()
        self.youtube_channels = self._initialize_youtube_db()
        self.video_fingerprints = {}  # Video hash to metadata
        self.investigation_cache: Dict[str, VideoIntelligence] = {}
    
    def _initialize_actor_db(self) -> Dict[str, CrisisActorProfile]:
        """Initialize crisis actor database (simulated)"""
        return {
            'actor_001': CrisisActorProfile(
                face_id='actor_001',
                name='David Wheeler',
                incident_appearances=[
                    {'incident': 'Sandy Hook', 'date': datetime(2012, 12, 14), 'role': 'parent'},
                    {'incident': 'Boston Marathon', 'date': datetime(2013, 4, 15), 'role': 'FBI agent'},
                ],
                acting_credits=['IMDB: Background Extra', 'SAG Member'],
                indicators=[CrisisActorIndicator.MULTIPLE_INCIDENTS, CrisisActorIndicator.PROFESSIONAL_ACTING],
                confidence=0.85
            ),
            'actor_002': CrisisActorProfile(
                face_id='actor_002',
                name='Unknown Female',
                incident_appearances=[
                    {'incident': 'Parkland Shooting', 'date': datetime(2018, 2, 14), 'role': 'witness'},
                    {'incident': 'Las Vegas Shooting', 'date': datetime(2017, 10, 1), 'role': 'survivor'},
                ],
                indicators=[CrisisActorIndicator.MULTIPLE_INCIDENTS, CrisisActorIndicator.SCRIPTED_DIALOGUE],
                confidence=0.72
            ),
        }
    
    def _initialize_deepfake_db(self) -> Dict:
        """Initialize deepfake detection signatures"""
        return {
            'facial_artifacts': {
                'pattern': 'blur_around_face',
                'confidence_threshold': 0.70
            },
            'temporal_inconsistency': {
                'pattern': 'frame_to_frame_discontinuity',
                'window_size': 5
            },
            'audio_desync': {
                'pattern': 'lip_sync_offset',
                'threshold_ms': 100
            },
        }
    
    def _initialize_youtube_db(self) -> Dict[str, YouTubeChannel]:
        """Initialize YouTube channel database (simulated)"""
        return {
            'UC_extremist_001': YouTubeChannel(
                channel_id='UC_extremist_001',
                channel_name='Patriot Freedom Network',
                subscriber_count=125000,
                video_count=487,
                total_views=8500000,
                creation_date=datetime(2018, 3, 15),
                upload_frequency='daily',
                content_themes=['conspiracy', 'false_flag', 'militia', 'prepping'],
                extremist_indicators=['anti_government', 'QAnon', 'white_nationalism']
            ),
            'UC_news_001': YouTubeChannel(
                channel_id='UC_news_001',
                channel_name='Local News Channel 5',
                subscriber_count=450000,
                video_count=12500,
                total_views=125000000,
                creation_date=datetime(2010, 1, 1),
                upload_frequency='daily',
                content_themes=['local_news', 'weather', 'crime']
            ),
        }
    
    def extract_metadata(self, video_path: str, platform: VideoSource = VideoSource.UNKNOWN) -> VideoMetadata:
        """
        Extract metadata from video file or URL
        
        Args:
            video_path: File path or URL
            platform: Source platform
        
        Returns:
            VideoMetadata object
        """
        # Simulate EXIF extraction
        metadata = VideoMetadata()
        metadata.platform = platform
        metadata.url = video_path
        
        # Simulate metadata extraction based on filename/URL patterns
        if 'youtube.com' in video_path or 'youtu.be' in video_path:
            metadata.platform = VideoSource.YOUTUBE
            # Extract video ID from URL
            match = re.search(r'(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})', video_path)
            if match:
                video_id = match.group(1)
                # Simulate API call for metadata
                metadata.title = f"Video {video_id}"
                metadata.uploader = "channel_unknown"
                metadata.upload_date = datetime.now() - timedelta(days=30)
        
        elif 'bodycam' in video_path.lower():
            metadata.platform = VideoSource.BODY_CAMERA
            metadata.camera_model = "Axon Body 3"
            metadata.camera_serial = "AB3-12345"
            # Body cameras have GPS
            metadata.geolocation = {'lat': 40.7128, 'lon': -74.0060}  # NYC
        
        elif 'cctv' in video_path.lower():
            metadata.platform = VideoSource.CCTV
            metadata.camera_model = "Hikvision DS-2CD2"
            metadata.resolution = "1080p"
        
        # Default values
        metadata.resolution = metadata.resolution or "1080p"
        metadata.fps = 30
        metadata.codec = "H.264"
        metadata.duration_seconds = 180  # 3 minutes
        
        return metadata
    
    def detect_faces(self, video_path: str, sample_rate: int = 30) -> List[FaceDetection]:
        """
        Detect faces in video frames
        
        Args:
            video_path: Video file or URL
            sample_rate: Analyze every Nth frame
        
        Returns:
            List of detected faces with tracking
        """
        # Simulate face detection across frames
        faces = []
        
        # Simulate detecting 2-3 people in crisis event video
        if 'shooting' in video_path.lower() or 'crisis' in video_path.lower():
            # Victim
            faces.append(FaceDetection(
                frame_number=45,
                timestamp_ms=1500,
                bounding_box=(100, 150, 200, 250),
                confidence=0.95,
                face_id='victim_001',
                emotion='fear',
                age_estimate=28,
                gender='male'
            ))
            
            # Witness/Crisis Actor
            faces.append(FaceDetection(
                frame_number=120,
                timestamp_ms=4000,
                bounding_box=(300, 100, 180, 220),
                confidence=0.92,
                face_id='actor_001',  # Known crisis actor
                emotion='distress',
                age_estimate=35,
                gender='male'
            ))
        
        elif 'bodycam' in video_path.lower():
            # Suspect
            faces.append(FaceDetection(
                frame_number=60,
                timestamp_ms=2000,
                bounding_box=(250, 180, 220, 280),
                confidence=0.88,
                face_id='suspect_001',
                emotion='anger',
                age_estimate=24,
                gender='male'
            ))
        
        return faces
    
    def detect_deepfake(self, video_path: str, faces: List[FaceDetection]) -> DeepfakeAnalysis:
        """
        Analyze video for deepfake manipulation
        
        Args:
            video_path: Video to analyze
            faces: Detected faces to check
        
        Returns:
            DeepfakeAnalysis results
        """
        indicators = []
        manipulated_frames = []
        confidence = 0.0
        
        # Check for deepfake indicators in filename/metadata
        if 'deepfake' in video_path.lower() or 'synthetic' in video_path.lower():
            indicators.append(DeepfakeIndicator.FACIAL_ARTIFACTS)
            indicators.append(DeepfakeIndicator.TEMPORAL_INCONSISTENCY)
            indicators.append(DeepfakeIndicator.AUDIO_DESYNC)
            manipulated_frames = [10, 45, 78, 120, 156]
            confidence = 0.89
        
        # Check face detection quality
        for face in faces:
            if face.confidence > 0.95:  # Too perfect = suspicious
                indicators.append(DeepfakeIndicator.RESOLUTION_ANOMALY)
                confidence = max(confidence, 0.65)
        
        is_deepfake = len(indicators) >= 2 and confidence > 0.60
        
        return DeepfakeAnalysis(
            is_deepfake=is_deepfake,
            confidence=confidence,
            indicators=indicators,
            manipulated_frames=manipulated_frames,
            details={
                'model': 'FaceForensics++ Ensemble',
                'frames_analyzed': 180,
                'manipulation_type': 'face_swap' if is_deepfake else None
            }
        )
    
    def detect_crisis_actors(self, faces: List[FaceDetection], 
                            incident_name: str, 
                            incident_date: datetime) -> List[CrisisActorProfile]:
        """
        Check if detected faces match known crisis actors
        
        Args:
            faces: Detected faces in video
            incident_name: Name of incident
            incident_date: Date of incident
        
        Returns:
            List of identified crisis actors
        """
        actors = []
        
        for face in faces:
            if face.face_id in self.crisis_actor_database:
                actor = self.crisis_actor_database[face.face_id]
                
                # Add this incident to appearances
                new_appearance = {
                    'incident': incident_name,
                    'date': incident_date,
                    'role': 'witness'
                }
                
                # Check if not already in list
                if not any(app['incident'] == incident_name for app in actor.incident_appearances):
                    actor.incident_appearances.append(new_appearance)
                
                actors.append(actor)
        
        return actors
    
    def analyze_youtube_channel(self, channel_id: str) -> YouTubeChannel:
        """
        Gather intelligence on YouTube channel
        
        Args:
            channel_id: YouTube channel ID
        
        Returns:
            Channel intelligence
        """
        # Check cache
        if channel_id in self.youtube_channels:
            return self.youtube_channels[channel_id]
        
        # Simulate API call
        channel = YouTubeChannel(
            channel_id=channel_id,
            channel_name=f"Channel {channel_id[:8]}",
            subscriber_count=15000,
            video_count=234,
            total_views=850000,
            creation_date=datetime.now() - timedelta(days=730),
            upload_frequency='weekly'
        )
        
        self.youtube_channels[channel_id] = channel
        return channel
    
    def extract_key_frames(self, video_path: str, num_frames: int = 10) -> List[int]:
        """
        Extract key frames for analysis
        
        Args:
            video_path: Video to analyze
            num_frames: Number of key frames to extract
        
        Returns:
            List of frame numbers
        """
        # Simulate scene detection and key frame extraction
        # In production, use scene change detection algorithms
        
        total_frames = 180 * 30  # 180 seconds * 30fps = 5400 frames
        interval = total_frames // num_frames
        
        key_frames = [i * interval for i in range(num_frames)]
        
        return key_frames
    
    def analyze_body_camera(self, video_path: str, 
                           officer_name: str,
                           incident_date: datetime) -> VideoIntelligence:
        """
        Specialized analysis for police body camera footage
        
        Args:
            video_path: Body camera video
            officer_name: Officer wearing camera
            incident_date: Date of incident
        
        Returns:
            Forensic analysis of body camera footage
        """
        # Extract metadata
        metadata = self.extract_metadata(video_path, VideoSource.BODY_CAMERA)
        
        # Detect faces
        faces = self.detect_faces(video_path)
        
        # Timestamp verification
        threat_indicators = []
        if not metadata.geolocation:
            threat_indicators.append("Missing GPS coordinates (tampering possible)")
        
        if not metadata.camera_serial:
            threat_indicators.append("No camera serial number (authenticity questionable)")
        
        # Check for editing
        if metadata.software and 'edit' in metadata.software.lower():
            threat_indicators.append(f"Video edited with {metadata.software} (evidence tampering)")
        
        intel = VideoIntelligence(
            video_id=hashlib.md5(video_path.encode()).hexdigest(),
            metadata=metadata,
            category=VideoCategory.POLICE_ENCOUNTER,
            faces_detected=faces,
            threat_indicators=threat_indicators
        )
        
        # Risk assessment
        if len(threat_indicators) >= 2:
            intel.risk_level = "HIGH"
            intel.operational_assessment = "EVIDENCE TAMPERING SUSPECTED - Multiple integrity violations"
        elif len(threat_indicators) == 1:
            intel.risk_level = "MODERATE"
            intel.operational_assessment = "Integrity concerns detected - Further verification needed"
        else:
            intel.risk_level = "LOW"
            intel.operational_assessment = "Body camera footage appears authentic"
        
        return intel
    
    def analyze_atrocity_video(self, video_path: str, 
                              location: str,
                              date: datetime) -> VideoIntelligence:
        """
        Analyze mass atrocity or execution video
        
        Args:
            video_path: Video URL or path
            location: Geographic location
            date: Date of atrocity
        
        Returns:
            Atrocity documentation analysis
        """
        metadata = self.extract_metadata(video_path)
        faces = self.detect_faces(video_path)
        
        intel = VideoIntelligence(
            video_id=hashlib.md5(video_path.encode()).hexdigest(),
            metadata=metadata,
            category=VideoCategory.ATROCITY,
            faces_detected=faces
        )
        
        # Victim counting
        victim_count = len([f for f in faces if f.emotion in ['fear', 'distress']])
        intel.threat_indicators.append(f"Estimated {victim_count} victims visible in footage")
        
        # Perpetrator detection
        perpetrator_count = len([f for f in faces if f.emotion in ['anger', 'neutral']])
        intel.threat_indicators.append(f"Estimated {perpetrator_count} perpetrators identified")
        
        # Geolocation verification
        if metadata.geolocation:
            intel.threat_indicators.append(f"GPS coordinates: {metadata.geolocation}")
        
        intel.risk_level = "CRITICAL"
        intel.operational_assessment = f"MASS ATROCITY DOCUMENTATION - {victim_count} victims, {location}, {date.strftime('%Y-%m-%d')}"
        
        return intel
    
    def investigate_video(self, video_path: str, 
                         incident_name: Optional[str] = None,
                         incident_date: Optional[datetime] = None,
                         check_deepfake: bool = True,
                         check_crisis_actors: bool = True) -> VideoIntelligence:
        """
        Comprehensive video forensic investigation
        
        Args:
            video_path: Video URL or file path
            incident_name: Name of incident (for crisis actor matching)
            incident_date: Date of incident
            check_deepfake: Whether to run deepfake detection
            check_crisis_actors: Whether to check for crisis actors
        
        Returns:
            Full video intelligence report
        """
        # Extract metadata
        metadata = self.extract_metadata(video_path)
        
        # Detect faces
        faces = self.detect_faces(video_path)
        
        # Deepfake detection
        deepfake_analysis = None
        if check_deepfake:
            deepfake_analysis = self.detect_deepfake(video_path, faces)
        
        # Crisis actor detection
        crisis_actors = []
        if check_crisis_actors and incident_name and incident_date:
            crisis_actors = self.detect_crisis_actors(faces, incident_name, incident_date)
        
        # YouTube channel analysis
        youtube_channel = None
        if metadata.platform == VideoSource.YOUTUBE and metadata.uploader:
            youtube_channel = self.analyze_youtube_channel(metadata.uploader)
        
        # Key frame extraction
        key_frames = self.extract_key_frames(video_path)
        
        # Build intelligence
        intel = VideoIntelligence(
            video_id=hashlib.md5(video_path.encode()).hexdigest(),
            metadata=metadata,
            faces_detected=faces,
            deepfake_analysis=deepfake_analysis,
            crisis_actors=crisis_actors,
            youtube_channel=youtube_channel,
            key_frames=key_frames
        )
        
        # Determine category
        if 'shooting' in video_path.lower():
            intel.category = VideoCategory.CRISIS_EVENT
        elif 'protest' in video_path.lower():
            intel.category = VideoCategory.PROTEST
        elif 'bodycam' in video_path.lower():
            intel.category = VideoCategory.POLICE_ENCOUNTER
        elif 'execution' in video_path.lower() or 'atrocity' in video_path.lower():
            intel.category = VideoCategory.ATROCITY
        
        # Threat assessment
        if deepfake_analysis and deepfake_analysis.is_deepfake:
            intel.threat_indicators.append(f"DEEPFAKE DETECTED (confidence: {deepfake_analysis.confidence:.2f})")
        
        if crisis_actors:
            actor_names = [a.name or a.face_id for a in crisis_actors]
            intel.threat_indicators.append(f"CRISIS ACTORS DETECTED: {', '.join(actor_names)}")
        
        # Risk level
        if len(crisis_actors) >= 1 or (deepfake_analysis and deepfake_analysis.confidence > 0.80):
            intel.risk_level = "CRITICAL"
            intel.operational_assessment = "FALSE FLAG INDICATORS - Crisis actors and/or deepfake detected"
        elif deepfake_analysis and deepfake_analysis.is_deepfake:
            intel.risk_level = "HIGH"
            intel.operational_assessment = "Deepfake manipulation detected - Video authenticity questionable"
        else:
            intel.risk_level = "LOW"
            intel.operational_assessment = "Video appears authentic"
        
        return intel


def test_video_forensics():
    """Comprehensive test suite for video forensics module"""
    
    print("="*80)
    print("VIDEO FORENSICS MODULE - TEST SUITE")
    print("="*80)
    
    analyzer = VideoForensicsAnalyzer()
    
    # TEST 1: Metadata extraction (YouTube)
    print("\nTEST 1: Metadata Extraction (YouTube)", end=" - ")
    metadata = analyzer.extract_metadata("https://youtube.com/watch?v=dQw4w9WgXcQ")
    assert metadata.platform == VideoSource.YOUTUBE, f"Expected YouTube, got {metadata.platform}"
    assert metadata.resolution == "1080p", f"Expected 1080p, got {metadata.resolution}"
    assert metadata.fps == 30, f"Expected 30fps, got {metadata.fps}"
    print("✓ PASSED")
    print(f"  - Platform: {metadata.platform.value}")
    print(f"  - Resolution: {metadata.resolution}")
    print(f"  - Codec: {metadata.codec}")
    
    # TEST 2: Body camera metadata (with GPS)
    print("\nTEST 2: Body Camera Metadata Extraction", end=" - ")
    bodycam_meta = analyzer.extract_metadata("officer_bodycam_2024.mp4", VideoSource.BODY_CAMERA)
    assert bodycam_meta.platform == VideoSource.BODY_CAMERA, "Should detect body camera"
    assert bodycam_meta.camera_model == "Axon Body 3", f"Expected Axon Body 3, got {bodycam_meta.camera_model}"
    assert bodycam_meta.geolocation is not None, "Body camera should have GPS"
    print("✓ PASSED")
    print(f"  - Camera: {bodycam_meta.camera_model}")
    print(f"  - Serial: {bodycam_meta.camera_serial}")
    print(f"  - GPS: {bodycam_meta.geolocation}")
    
    # TEST 3: Face detection
    print("\nTEST 3: Face Detection in Crisis Event", end=" - ")
    faces = analyzer.detect_faces("school_shooting_witness_video.mp4")
    assert len(faces) >= 1, f"Should detect at least 1 face, found {len(faces)}"
    
    # Check for known crisis actor
    actor_face = next((f for f in faces if f.face_id == 'actor_001'), None)
    assert actor_face is not None, "Should detect known crisis actor (actor_001)"
    assert actor_face.emotion in ['distress', 'fear'], f"Expected distress/fear, got {actor_face.emotion}"
    print("✓ PASSED")
    print(f"  - Faces detected: {len(faces)}")
    print(f"  - Crisis actor: {actor_face.face_id} (emotion: {actor_face.emotion})")
    
    # TEST 4: Deepfake detection
    print("\nTEST 4: Deepfake Detection", end=" - ")
    deepfake_faces = [FaceDetection(
        frame_number=10,
        timestamp_ms=333,
        bounding_box=(100, 100, 200, 200),
        confidence=0.97,
        face_id='fake_001'
    )]
    deepfake_analysis = analyzer.detect_deepfake("deepfake_politician_speech.mp4", deepfake_faces)
    
    assert deepfake_analysis.is_deepfake == True, "Should detect deepfake"
    assert deepfake_analysis.confidence >= 0.60, f"Confidence should be >=0.60, got {deepfake_analysis.confidence}"
    assert DeepfakeIndicator.FACIAL_ARTIFACTS in deepfake_analysis.indicators, "Should detect facial artifacts"
    print("✓ PASSED")
    print(f"  - Is deepfake: {deepfake_analysis.is_deepfake}")
    print(f"  - Confidence: {deepfake_analysis.confidence:.2f}")
    print(f"  - Indicators: {[i.value for i in deepfake_analysis.indicators]}")
    
    # TEST 5: Crisis actor detection
    print("\nTEST 5: Crisis Actor Detection", end=" - ")
    crisis_faces = [
        FaceDetection(frame_number=45, timestamp_ms=1500, bounding_box=(100, 150, 200, 250),
                     confidence=0.95, face_id='actor_001'),  # Known crisis actor
    ]
    actors = analyzer.detect_crisis_actors(crisis_faces, "School Shooting XYZ", datetime(2024, 11, 1))
    
    assert len(actors) >= 1, f"Should detect at least 1 crisis actor, found {len(actors)}"
    assert actors[0].face_id == 'actor_001', f"Expected actor_001, got {actors[0].face_id}"
    assert CrisisActorIndicator.MULTIPLE_INCIDENTS in actors[0].indicators, "Should flag multiple incidents"
    assert len(actors[0].incident_appearances) >= 2, "Actor should appear in multiple incidents"
    print("✓ PASSED")
    print(f"  - Crisis actor: {actors[0].name} ({actors[0].face_id})")
    print(f"  - Incidents: {len(actors[0].incident_appearances)}")
    print(f"  - Confidence: {actors[0].confidence:.2f}")
    
    # TEST 6: Body camera forensics
    print("\nTEST 6: Body Camera Forensic Analysis", end=" - ")
    bodycam_intel = analyzer.analyze_body_camera(
        "officer_bodycam_shooting.mp4",
        "Officer Smith",
        datetime(2024, 10, 15)
    )
    
    assert bodycam_intel.category == VideoCategory.POLICE_ENCOUNTER, "Should categorize as police encounter"
    assert bodycam_intel.metadata.platform == VideoSource.BODY_CAMERA, "Should detect body camera source"
    assert bodycam_intel.metadata.geolocation is not None, "Should extract GPS coordinates"
    print("✓ PASSED")
    print(f"  - Category: {bodycam_intel.category.value}")
    print(f"  - Risk level: {bodycam_intel.risk_level}")
    print(f"  - Assessment: {bodycam_intel.operational_assessment}")
    
    # TEST 7: Atrocity video analysis
    print("\nTEST 7: Mass Atrocity Video Analysis", end=" - ")
    atrocity_intel = analyzer.analyze_atrocity_video(
        "execution_video_rwanda.mp4",
        "Kigali, Rwanda",
        datetime(1994, 4, 7)
    )
    
    assert atrocity_intel.category == VideoCategory.ATROCITY, "Should categorize as atrocity"
    assert atrocity_intel.risk_level == "CRITICAL", f"Risk should be CRITICAL, got {atrocity_intel.risk_level}"
    assert len(atrocity_intel.threat_indicators) >= 1, "Should have threat indicators"
    assert "victims" in atrocity_intel.threat_indicators[0].lower(), "Should count victims"
    print("✓ PASSED")
    print(f"  - Risk level: {atrocity_intel.risk_level}")
    print(f"  - Threat indicators: {len(atrocity_intel.threat_indicators)}")
    print(f"  - Assessment: {atrocity_intel.operational_assessment}")
    
    # TEST 8: Comprehensive investigation (false flag scenario)
    print("\nTEST 8: False Flag Investigation (Crisis Actor + Deepfake)", end=" - ")
    intel = analyzer.investigate_video(
        "deepfake_school_shooting_witness.mp4",
        incident_name="Parkland Shooting",
        incident_date=datetime(2018, 2, 14),
        check_deepfake=True,
        check_crisis_actors=True
    )
    
    # Should detect both deepfake and crisis actor
    assert intel.deepfake_analysis is not None, "Should run deepfake analysis"
    assert len(intel.crisis_actors) >= 1, "Should detect crisis actors"
    assert intel.risk_level == "CRITICAL", f"Risk should be CRITICAL, got {intel.risk_level}"
    assert "FALSE FLAG" in intel.operational_assessment, "Should flag as false flag"
    print("✓ PASSED")
    print(f"  - Deepfake detected: {intel.deepfake_analysis.is_deepfake}")
    print(f"  - Crisis actors: {len(intel.crisis_actors)}")
    print(f"  - Risk level: {intel.risk_level}")
    print(f"  - Assessment: {intel.operational_assessment}")
    
    print("\n" + "="*80)
    print("ALL TESTS PASSED ✓")
    print("="*80)


if __name__ == '__main__':
    test_video_forensics()
