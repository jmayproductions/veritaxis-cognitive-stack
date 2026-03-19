export type LogoType = "square" | "banner";

export interface MediaDimensions {
  width: number;
  height: number;
  size: number;
  exif?: Record<string, unknown> | null;
}

export interface OrganizationLogo {
  id: string;
  type: LogoType;
  data: string;
  fileName: string;
  uploadedAt: string;
  metadata?: MediaDimensions;
}

export interface PanoramicPhotoMetadata extends MediaDimensions {
  aspectRatio: number;
}

export interface PanoramicPhoto {
  id: string;
  data: string;
  fileName: string;
  uploadedAt: string;
  metadata?: PanoramicPhotoMetadata;
  gpsCoordinates?: {
    latitude: number;
    longitude: number;
  };
  description?: string;
  tags: string[];
}

export interface ChainOfCustodyEntry {
  officer: string;
  timestamp: string;
  action: string;
  notes?: string;
}

export interface ForensicPhotoAnalysis {
  verified: boolean;
  authenticity_score?: number;
  notes: string[];
  anomalies: string[];
}

export interface ForensicPhoto {
  id: string;
  data: string;
  fileName: string;
  uploadedAt: string;
  metadata: MediaDimensions;
  forensicData: {
    caseNumber?: string;
    evidenceTag?: string;
    photographer?: string;
    location?: string;
    timestamp?: string;
    description: string;
    tags: string[];
    chain_of_custody: ChainOfCustodyEntry[];
  };
  analysis?: ForensicPhotoAnalysis;
}
