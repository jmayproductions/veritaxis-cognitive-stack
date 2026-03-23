from .state import State, UserFacingError

class BackendAPI:
    def __init__(self):
        self.state = State(
            documents=[],
            current_document_path=None,
            recent_document_paths=[],
            clipboard_manifest=None,
            is_release_build=True,
            error=None,
            startup_finalized=False,
            onboarding_step=None,
            update_step=None,
            about_dialog_open=False,
            commit_hash=None,
        )

    def get_state(self):
        """Fetch the current application state."""
        return self.state

    def show_error_message(self, title: str, summary: str, details: str):
        """Display an error message."""
        self.state.error = UserFacingError(
            key="error", title=title, summary=summary, details=details
        )

    def request_install_update(self):
        """Request an update installation."""
        self.state.update_step = "UpdateRequested"

    def acknowledge_error(self):
        """Acknowledge the current error."""
        self.state.error = None

    def open_about_dialog(self):
        """Open the About dialog."""
        self.state.about_dialog_open = True
