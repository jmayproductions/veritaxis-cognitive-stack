"""
Distribution and Licensing Knowledge Base
Contains knowledge about software distribution, licensing, and protection
"""

class DistributionLicensingKnowledgeBase:
    """Knowledge base for distribution and licensing systems"""
    
    def __init__(self):
        self.knowledge = {
            "license_management": {
                "description": "License validation and copy protection systems",
                "features": [
                    "Hardware fingerprinting for license binding",
                    "Online license activation/deactivation",
                    "Trial period management",
                    "Non-blocking license validation in audio callback"
                ],
                "code": "// License management system\n// Hardware fingerprinting, online activation, trial management"
            },
            
            "installation_packaging": {
                "description": "Installation and packaging for multiple platforms",
                "features": [
                    "Multi-format plugin installation (VST3/AU/AAX)",
                    "Preset and resource deployment",
                    "InnoSetup (Windows) and PKG (macOS) generation",
                    "Plugin component registration"
                ],
                "code": "// Installation and packaging\n// Multi-format installers, preset deployment, component registration"
            },
            
            "software_protection": {
                "description": "Software protection and anti-piracy measures",
                "features": [
                    "String obfuscation techniques",
                    "Binary integrity checks",
                    "Anti-debugging measures",
                    "Secure OS keychain integration"
                ],
                "code": "// Software protection\n// Obfuscation, integrity checks, anti-debugging, secure storage"
            },
            
            "update_systems": {
                "description": "Auto-update and distribution systems",
                "features": [
                    "Auto-update with version checking",
                    "SHA-256 verification for updates",
                    "Delta patch generation",
                    "Privacy-respecting analytics and crash reporting"
                ],
                "code": "// Update and distribution systems\n// Auto-update, version checking, crash reporting, analytics"
            }
        }
    
    def get_knowledge(self, category: str) -> dict:
        """Retrieve knowledge for a specific category"""
        return self.knowledge.get(category, {})
    
    def get_all_categories(self) -> list:
        """Get list of all knowledge categories"""
        return list(self.knowledge.keys())
