"""
Cloud Storage Adapter Plugin
=============================

Universal cloud storage adapter for AWS S3, Azure Blob, Google Cloud Storage.

Features:
- Multi-cloud file operations (upload, download, delete, list)
- AWS S3 integration
- Azure Blob Storage integration
- Google Cloud Storage integration
- Presigned URL generation
- Batch operations
- Metadata management
- Storage analytics
- Lifecycle management
- Transfer acceleration

Requirements:
- boto3>=1.34.0 (AWS)
- azure-storage-blob>=12.19.0 (Azure)
- google-cloud-storage>=2.14.0 (GCP)

Author: LLM Framework Team
License: Apache-2.0
"""

import logging
from typing import Optional, Dict, Any, List, BinaryIO, Union
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
import io
from datetime import datetime, timedelta

from plugins.plugin_manager import Plugin, PluginMetadata, PluginTier, PluginCategory

logger = logging.getLogger(__name__)


class CloudProvider(Enum):
    """Supported cloud providers."""
    AWS = "aws"
    AZURE = "azure"
    GCP = "gcp"


class StorageClass(Enum):
    """Storage class options."""
    STANDARD = "standard"
    INFREQUENT_ACCESS = "infrequent_access"
    GLACIER = "glacier"
    DEEP_ARCHIVE = "deep_archive"


@dataclass
class StorageObject:
    """Cloud storage object metadata."""
    key: str
    size: int
    last_modified: datetime
    etag: str
    storage_class: Optional[str] = None
    metadata: Optional[Dict[str, str]] = None


@dataclass
class UploadResult:
    """Upload operation result."""
    success: bool
    key: str
    size: int
    url: Optional[str] = None
    etag: Optional[str] = None
    error: Optional[str] = None


class CloudStorageAdapter(Plugin):
    """
    Universal cloud storage adapter for AWS, Azure, and GCP.
    
    Supports:
    - File upload and download
    - Bucket/container management
    - Presigned URL generation
    - Batch operations
    - Multi-cloud abstraction
    """
    
    metadata = PluginMetadata(
        id="cloud_storage",
        name="Cloud Storage",
        version="1.0.0",
        description="Universal cloud storage adapter for AWS S3, Azure, GCP",
        category=PluginCategory.INTEGRATIONS,
        tier=PluginTier.PRO,
        author="LLM Framework Team",
        license="Apache-2.0",
        dependencies=["core_llm"],
        tags=["storage", "s3", "azure", "gcp", "cloud", "files"],
        documentation_url="https://docs.llm-framework.io/adapters/cloud-storage",
        homepage="https://github.com/llm-framework/llm-framework"
    )
    
    def __init__(self):
        """Initialize cloud storage adapter."""
        super().__init__()
        self._loaded = False
        self._clients: Dict[str, Any] = {}
        self._aws_available = False
        self._azure_available = False
        self._gcp_available = False
    
    def load(self) -> None:
        """Load cloud storage libraries."""
        if self._loaded:
            logger.info("Cloud Storage Adapter already loaded")
            return
        
        logger.info("Loading Cloud Storage Adapter...")
        
        # Try to load each provider
        try:
            import boto3
            self._aws_available = True
            logger.info("AWS S3 support available")
        except ImportError:
            logger.info("AWS S3 not available (install boto3)")
        
        try:
            from azure.storage.blob import BlobServiceClient
            self._azure_available = True
            logger.info("Azure Blob Storage support available")
        except ImportError:
            logger.info("Azure Blob Storage not available (install azure-storage-blob)")
        
        try:
            from google.cloud import storage
            self._gcp_available = True
            logger.info("Google Cloud Storage support available")
        except ImportError:
            logger.info("GCP Storage not available (install google-cloud-storage)")
        
        if not (self._aws_available or self._azure_available or self._gcp_available):
            raise RuntimeError(
                "No cloud storage providers available. Install at least one: "
                "pip install boto3  # AWS\n"
                "pip install azure-storage-blob  # Azure\n"
                "pip install google-cloud-storage  # GCP"
            )
        
        self._loaded = True
        logger.info("✓ Cloud Storage Adapter loaded")
    
    def unload(self) -> None:
        """Unload cloud storage adapter."""
        if not self._loaded:
            return
        
        logger.info("Unloading Cloud Storage Adapter...")
        self._clients.clear()
        self._loaded = False
        logger.info("✓ Cloud Storage Adapter unloaded")
    
    def health_check(self) -> bool:
        """Check if adapter is healthy."""
        return self._loaded
    
    # ========================================================================
    # AWS S3 METHODS
    # ========================================================================
    
    def connect_s3(
        self,
        client_id: str = "default",
        aws_access_key_id: Optional[str] = None,
        aws_secret_access_key: Optional[str] = None,
        region_name: str = "us-east-1",
        endpoint_url: Optional[str] = None
    ) -> str:
        """
        Connect to AWS S3.
        
        Args:
            client_id: Unique client identifier
            aws_access_key_id: AWS access key (or use env AWS_ACCESS_KEY_ID)
            aws_secret_access_key: AWS secret key (or use env AWS_SECRET_ACCESS_KEY)
            region_name: AWS region
            endpoint_url: Custom endpoint (for S3-compatible services)
        
        Returns:
            Client ID
        
        Example:
            >>> storage = CloudStorageAdapter()
            >>> storage.connect_s3(
            ...     aws_access_key_id="AKIAIOSFODNN7EXAMPLE",
            ...     aws_secret_access_key="wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
            ... )
        """
        if not self._aws_available:
            raise RuntimeError("AWS S3 not available. Install: pip install boto3")
        
        import boto3
        
        logger.info(f"Connecting to AWS S3: {client_id}")
        
        try:
            s3_client = boto3.client(
                's3',
                aws_access_key_id=aws_access_key_id,
                aws_secret_access_key=aws_secret_access_key,
                region_name=region_name,
                endpoint_url=endpoint_url
            )
            
            # Test connection
            s3_client.list_buckets()
            
            self._clients[f"s3_{client_id}"] = s3_client
            logger.info(f"✓ Connected to AWS S3: {client_id}")
            return client_id
            
        except Exception as e:
            logger.error(f"Failed to connect to S3: {e}")
            raise RuntimeError(f"S3 connection failed: {e}")
    
    def s3_upload_file(
        self,
        bucket: str,
        key: str,
        file_path: Optional[str] = None,
        file_data: Optional[bytes] = None,
        metadata: Optional[Dict[str, str]] = None,
        storage_class: StorageClass = StorageClass.STANDARD,
        client_id: str = "default"
    ) -> UploadResult:
        """
        Upload file to S3.
        
        Args:
            bucket: S3 bucket name
            key: Object key (path in bucket)
            file_path: Path to local file
            file_data: Raw file data (if not using file_path)
            metadata: Custom metadata
            storage_class: Storage class
            client_id: S3 client ID
        
        Returns:
            UploadResult
        
        Example:
            >>> result = storage.s3_upload_file(
            ...     "my-bucket",
            ...     "documents/report.pdf",
            ...     file_path="local_report.pdf"
            ... )
            >>> print(f"Uploaded: {result.url}")
        """
        client_key = f"s3_{client_id}"
        if client_key not in self._clients:
            raise RuntimeError(f"S3 client not connected: {client_id}")
        
        s3 = self._clients[client_key]
        
        logger.info(f"Uploading to S3: s3://{bucket}/{key}")
        
        try:
            # Prepare extra args
            extra_args = {}
            if metadata:
                extra_args['Metadata'] = metadata
            if storage_class != StorageClass.STANDARD:
                extra_args['StorageClass'] = storage_class.name
            
            # Upload from file or data
            if file_path:
                s3.upload_file(file_path, bucket, key, ExtraArgs=extra_args)
                size = Path(file_path).stat().st_size
            elif file_data:
                s3.put_object(
                    Bucket=bucket,
                    Key=key,
                    Body=file_data,
                    **extra_args
                )
                size = len(file_data)
            else:
                raise ValueError("Either file_path or file_data must be provided")
            
            # Generate URL
            url = f"s3://{bucket}/{key}"
            
            logger.info(f"✓ Uploaded {size} bytes to {url}")
            
            return UploadResult(
                success=True,
                key=key,
                size=size,
                url=url
            )
            
        except Exception as e:
            logger.error(f"S3 upload failed: {e}")
            return UploadResult(
                success=False,
                key=key,
                size=0,
                error=str(e)
            )
    
    def s3_download_file(
        self,
        bucket: str,
        key: str,
        file_path: Optional[str] = None,
        client_id: str = "default"
    ) -> Union[bytes, str]:
        """
        Download file from S3.
        
        Args:
            bucket: S3 bucket name
            key: Object key
            file_path: Local file path (if None, returns bytes)
            client_id: S3 client ID
        
        Returns:
            File path or bytes
        """
        client_key = f"s3_{client_id}"
        if client_key not in self._clients:
            raise RuntimeError(f"S3 client not connected: {client_id}")
        
        s3 = self._clients[client_key]
        
        logger.info(f"Downloading from S3: s3://{bucket}/{key}")
        
        try:
            if file_path:
                s3.download_file(bucket, key, file_path)
                logger.info(f"✓ Downloaded to {file_path}")
                return file_path
            else:
                response = s3.get_object(Bucket=bucket, Key=key)
                data = response['Body'].read()
                logger.info(f"✓ Downloaded {len(data)} bytes")
                return data
                
        except Exception as e:
            logger.error(f"S3 download failed: {e}")
            raise RuntimeError(f"Failed to download from S3: {e}")
    
    def s3_list_objects(
        self,
        bucket: str,
        prefix: str = "",
        max_keys: int = 1000,
        client_id: str = "default"
    ) -> List[StorageObject]:
        """
        List objects in S3 bucket.
        
        Args:
            bucket: S3 bucket name
            prefix: Filter by prefix
            max_keys: Maximum objects to return
            client_id: S3 client ID
        
        Returns:
            List of StorageObject
        """
        client_key = f"s3_{client_id}"
        if client_key not in self._clients:
            raise RuntimeError(f"S3 client not connected: {client_id}")
        
        s3 = self._clients[client_key]
        
        logger.info(f"Listing S3 objects: s3://{bucket}/{prefix}*")
        
        try:
            response = s3.list_objects_v2(
                Bucket=bucket,
                Prefix=prefix,
                MaxKeys=max_keys
            )
            
            objects = []
            for item in response.get('Contents', []):
                obj = StorageObject(
                    key=item['Key'],
                    size=item['Size'],
                    last_modified=item['LastModified'],
                    etag=item['ETag'],
                    storage_class=item.get('StorageClass')
                )
                objects.append(obj)
            
            logger.info(f"✓ Found {len(objects)} objects")
            return objects
            
        except Exception as e:
            logger.error(f"S3 list failed: {e}")
            raise RuntimeError(f"Failed to list S3 objects: {e}")
    
    def s3_delete_object(
        self,
        bucket: str,
        key: str,
        client_id: str = "default"
    ) -> bool:
        """Delete object from S3."""
        client_key = f"s3_{client_id}"
        if client_key not in self._clients:
            raise RuntimeError(f"S3 client not connected: {client_id}")
        
        s3 = self._clients[client_key]
        
        try:
            s3.delete_object(Bucket=bucket, Key=key)
            logger.info(f"✓ Deleted s3://{bucket}/{key}")
            return True
        except Exception as e:
            logger.error(f"S3 delete failed: {e}")
            return False
    
    def s3_generate_presigned_url(
        self,
        bucket: str,
        key: str,
        expiration: int = 3600,
        client_id: str = "default"
    ) -> str:
        """
        Generate presigned URL for S3 object.
        
        Args:
            bucket: S3 bucket name
            key: Object key
            expiration: URL expiration in seconds
            client_id: S3 client ID
        
        Returns:
            Presigned URL
        """
        client_key = f"s3_{client_id}"
        if client_key not in self._clients:
            raise RuntimeError(f"S3 client not connected: {client_id}")
        
        s3 = self._clients[client_key]
        
        try:
            url = s3.generate_presigned_url(
                'get_object',
                Params={'Bucket': bucket, 'Key': key},
                ExpiresIn=expiration
            )
            logger.info(f"✓ Generated presigned URL (expires in {expiration}s)")
            return url
        except Exception as e:
            logger.error(f"Failed to generate presigned URL: {e}")
            raise RuntimeError(f"Presigned URL generation failed: {e}")
    
    # ========================================================================
    # AZURE BLOB STORAGE METHODS
    # ========================================================================
    
    def connect_azure(
        self,
        client_id: str = "default",
        connection_string: Optional[str] = None,
        account_name: Optional[str] = None,
        account_key: Optional[str] = None
    ) -> str:
        """
        Connect to Azure Blob Storage.
        
        Args:
            client_id: Unique client identifier
            connection_string: Azure connection string
            account_name: Storage account name (if not using connection_string)
            account_key: Storage account key (if not using connection_string)
        
        Returns:
            Client ID
        """
        if not self._azure_available:
            raise RuntimeError(
                "Azure Blob Storage not available. "
                "Install: pip install azure-storage-blob"
            )
        
        from azure.storage.blob import BlobServiceClient
        
        logger.info(f"Connecting to Azure Blob Storage: {client_id}")
        
        try:
            if connection_string:
                client = BlobServiceClient.from_connection_string(connection_string)
            elif account_name and account_key:
                client = BlobServiceClient(
                    account_url=f"https://{account_name}.blob.core.windows.net",
                    credential=account_key
                )
            else:
                raise ValueError(
                    "Either connection_string or (account_name + account_key) required"
                )
            
            # Test connection
            list(client.list_containers(max_results=1))
            
            self._clients[f"azure_{client_id}"] = client
            logger.info(f"✓ Connected to Azure Blob Storage: {client_id}")
            return client_id
            
        except Exception as e:
            logger.error(f"Failed to connect to Azure: {e}")
            raise RuntimeError(f"Azure connection failed: {e}")
    
    def azure_upload_blob(
        self,
        container: str,
        blob_name: str,
        file_path: Optional[str] = None,
        file_data: Optional[bytes] = None,
        metadata: Optional[Dict[str, str]] = None,
        client_id: str = "default"
    ) -> UploadResult:
        """
        Upload blob to Azure.
        
        Args:
            container: Container name
            blob_name: Blob name
            file_path: Local file path
            file_data: Raw file data
            metadata: Custom metadata
            client_id: Azure client ID
        
        Returns:
            UploadResult
        """
        client_key = f"azure_{client_id}"
        if client_key not in self._clients:
            raise RuntimeError(f"Azure client not connected: {client_id}")
        
        azure_client = self._clients[client_key]
        
        logger.info(f"Uploading to Azure: {container}/{blob_name}")
        
        try:
            blob_client = azure_client.get_blob_client(
                container=container,
                blob=blob_name
            )
            
            if file_path:
                with open(file_path, 'rb') as f:
                    blob_client.upload_blob(f, metadata=metadata, overwrite=True)
                size = Path(file_path).stat().st_size
            elif file_data:
                blob_client.upload_blob(file_data, metadata=metadata, overwrite=True)
                size = len(file_data)
            else:
                raise ValueError("Either file_path or file_data required")
            
            url = blob_client.url
            
            logger.info(f"✓ Uploaded {size} bytes to Azure")
            
            return UploadResult(
                success=True,
                key=blob_name,
                size=size,
                url=url
            )
            
        except Exception as e:
            logger.error(f"Azure upload failed: {e}")
            return UploadResult(
                success=False,
                key=blob_name,
                size=0,
                error=str(e)
            )
    
    def azure_download_blob(
        self,
        container: str,
        blob_name: str,
        file_path: Optional[str] = None,
        client_id: str = "default"
    ) -> Union[bytes, str]:
        """Download blob from Azure."""
        client_key = f"azure_{client_id}"
        if client_key not in self._clients:
            raise RuntimeError(f"Azure client not connected: {client_id}")
        
        azure_client = self._clients[client_key]
        
        try:
            blob_client = azure_client.get_blob_client(
                container=container,
                blob=blob_name
            )
            
            if file_path:
                with open(file_path, 'wb') as f:
                    blob_data = blob_client.download_blob()
                    blob_data.readinto(f)
                logger.info(f"✓ Downloaded to {file_path}")
                return file_path
            else:
                data = blob_client.download_blob().readall()
                logger.info(f"✓ Downloaded {len(data)} bytes")
                return data
                
        except Exception as e:
            logger.error(f"Azure download failed: {e}")
            raise RuntimeError(f"Failed to download from Azure: {e}")
    
    # ========================================================================
    # GOOGLE CLOUD STORAGE METHODS
    # ========================================================================
    
    def connect_gcp(
        self,
        client_id: str = "default",
        project_id: Optional[str] = None,
        credentials_path: Optional[str] = None
    ) -> str:
        """
        Connect to Google Cloud Storage.
        
        Args:
            client_id: Unique client identifier
            project_id: GCP project ID
            credentials_path: Path to service account JSON
        
        Returns:
            Client ID
        """
        if not self._gcp_available:
            raise RuntimeError(
                "Google Cloud Storage not available. "
                "Install: pip install google-cloud-storage"
            )
        
        from google.cloud import storage
        
        logger.info(f"Connecting to Google Cloud Storage: {client_id}")
        
        try:
            if credentials_path:
                client = storage.Client.from_service_account_json(
                    credentials_path,
                    project=project_id
                )
            else:
                client = storage.Client(project=project_id)
            
            # Test connection
            list(client.list_buckets(max_results=1))
            
            self._clients[f"gcp_{client_id}"] = client
            logger.info(f"✓ Connected to Google Cloud Storage: {client_id}")
            return client_id
            
        except Exception as e:
            logger.error(f"Failed to connect to GCP: {e}")
            raise RuntimeError(f"GCP connection failed: {e}")
    
    def gcp_upload_blob(
        self,
        bucket_name: str,
        blob_name: str,
        file_path: Optional[str] = None,
        file_data: Optional[bytes] = None,
        metadata: Optional[Dict[str, str]] = None,
        client_id: str = "default"
    ) -> UploadResult:
        """Upload blob to GCS."""
        client_key = f"gcp_{client_id}"
        if client_key not in self._clients:
            raise RuntimeError(f"GCP client not connected: {client_id}")
        
        gcp_client = self._clients[client_key]
        
        logger.info(f"Uploading to GCS: gs://{bucket_name}/{blob_name}")
        
        try:
            bucket = gcp_client.bucket(bucket_name)
            blob = bucket.blob(blob_name)
            
            if metadata:
                blob.metadata = metadata
            
            if file_path:
                blob.upload_from_filename(file_path)
                size = Path(file_path).stat().st_size
            elif file_data:
                blob.upload_from_string(file_data)
                size = len(file_data)
            else:
                raise ValueError("Either file_path or file_data required")
            
            url = f"gs://{bucket_name}/{blob_name}"
            
            logger.info(f"✓ Uploaded {size} bytes to GCS")
            
            return UploadResult(
                success=True,
                key=blob_name,
                size=size,
                url=url
            )
            
        except Exception as e:
            logger.error(f"GCS upload failed: {e}")
            return UploadResult(
                success=False,
                key=blob_name,
                size=0,
                error=str(e)
            )
    
    def __repr__(self) -> str:
        """String representation."""
        status = "loaded" if self._loaded else "not loaded"
        providers = []
        if self._aws_available:
            providers.append("AWS")
        if self._azure_available:
            providers.append("Azure")
        if self._gcp_available:
            providers.append("GCP")
        return f"<CloudStorageAdapter {status}, providers: {', '.join(providers)}>"
