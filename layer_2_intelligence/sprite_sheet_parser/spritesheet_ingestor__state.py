from enum import Enum
from typing import List, Optional

class OnboardingStep(Enum):
    NotStarted = "NotStarted"
    ImportFrame = "ImportFrame"
    CreateAnimation = "CreateAnimation"
    PlaceFrameOnTimeline = "PlaceFrameOnTimeline"
    Completed = "Completed"

class UpdateStep(Enum):
    Idle = "Idle"
    UpdateAvailable = "UpdateAvailable"
    UpdateRequested = "UpdateRequested"
    InstallingUpdate = "InstallingUpdate"

class ClipboardManifest(Enum):
    Animations = "Animations"
    Keyframes = "Keyframes"
    Hitboxes = "Hitboxes"

class UserFacingError:
    def __init__(self, key: str, title: str, summary: str, details: str):
        self.key = key
        self.title = title
        self.summary = summary
        self.details = details

class RecentDocument:
    def __init__(self, path: str, name: str):
        self.path = path
        self.name = name

class State:
    def __init__(
        self,
        documents: List[str],
        current_document_path: Optional[str],
        recent_document_paths: List[RecentDocument],
        clipboard_manifest: Optional[ClipboardManifest],
        is_release_build: bool,
        error: Optional[UserFacingError],
        startup_finalized: bool,
        onboarding_step: OnboardingStep,
        update_step: UpdateStep,
        about_dialog_open: bool,
        commit_hash: Optional[str],
    ):
        self.documents = documents
        self.current_document_path = current_document_path
        self.recent_document_paths = recent_document_paths
        self.clipboard_manifest = clipboard_manifest
        self.is_release_build = is_release_build
        self.error = error
        self.startup_finalized = startup_finalized
        self.onboarding_step = onboarding_step
        self.update_step = update_step
        self.about_dialog_open = about_dialog_open
        self.commit_hash = commit_hash
