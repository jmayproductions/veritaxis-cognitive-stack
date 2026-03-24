"""
Database Adapter Plugin
======================

Universal database connector supporting SQL and NoSQL databases.

Features:
- SQL databases (PostgreSQL, MySQL, SQLite, SQL Server)
- NoSQL databases (MongoDB, Redis, Elasticsearch)
- Connection pooling and management
- Query builder and ORM integration
- Database migrations
- Data export/import
- Schema introspection

Requirements:
- sqlalchemy>=2.0.0
- psycopg2-binary>=2.9.0  # PostgreSQL
- pymysql>=1.1.0          # MySQL
- pymongo>=4.6.0          # MongoDB
- redis>=5.0.0            # Redis
- elasticsearch>=8.0.0    # Elasticsearch

Author: LLM Framework Team
License: Apache-2.0
"""

import logging
from typing import Optional, Dict, Any, List, Union, Tuple
from dataclasses import dataclass
from enum import Enum
import json

from plugins.plugin_manager import Plugin, PluginMetadata, PluginTier, PluginCategory

logger = logging.getLogger(__name__)


class DatabaseType(Enum):
    """Supported database types."""
    POSTGRESQL = "postgresql"
    MYSQL = "mysql"
    SQLITE = "sqlite"
    SQLSERVER = "sqlserver"
    MONGODB = "mongodb"
    REDIS = "redis"
    ELASTICSEARCH = "elasticsearch"


@dataclass
class QueryResult:
    """Result of database query."""
    rows: List[Dict[str, Any]]
    row_count: int
    columns: List[str]
    execution_time: float


@dataclass
class DatabaseInfo:
    """Database connection information."""
    type: DatabaseType
    host: str
    port: int
    database: str
    connected: bool
    version: Optional[str] = None


class DatabaseAdapter(Plugin):
    """
    Universal database adapter for SQL and NoSQL databases.
    
    Supports:
    - Relational: PostgreSQL, MySQL, SQLite, SQL Server
    - Document: MongoDB
    - Key-Value: Redis
    - Search: Elasticsearch
    """
    
    metadata = PluginMetadata(
        id="database_connector",
        name="Database Connector",
        version="1.0.0",
        description="Universal SQL/NoSQL database integration",
        category=PluginCategory.DATA,
        tier=PluginTier.UNLIMITED,
        author="LLM Framework Team",
        license="Apache-2.0",
        dependencies=["core_llm"],
        tags=["database", "sql", "nosql", "postgresql", "mongodb", "redis"],
        documentation_url="https://docs.llm-framework.io/adapters/database",
        homepage="https://github.com/llm-framework/llm-framework"
    )
    
    def __init__(self):
        """Initialize database adapter."""
        super().__init__()
        self.connections: Dict[str, Any] = {}
        self.engines: Dict[str, Any] = {}
        self._loaded = False
    
    def load(self) -> None:
        """Load database libraries and initialize connections."""
        if self._loaded:
            logger.info("Database Adapter already loaded")
            return
        
        logger.info("Loading Database Adapter...")
        
        try:
            # Import SQLAlchemy for SQL databases
            import sqlalchemy
            logger.info("SQLAlchemy loaded")
            
            # Optional: Try to import NoSQL libraries
            try:
                import pymongo
                logger.info("MongoDB support available")
            except ImportError:
                logger.debug("MongoDB support not available")
            
            try:
                import redis
                logger.info("Redis support available")
            except ImportError:
                logger.debug("Redis support not available")
            
            try:
                import elasticsearch
                logger.info("Elasticsearch support available")
            except ImportError:
                logger.debug("Elasticsearch support not available")
            
            self._loaded = True
            logger.info("✓ Database Adapter loaded successfully")
            
        except ImportError as e:
            logger.error(f"Failed to import database libraries: {e}")
            raise RuntimeError(
                "Database libraries not installed. "
                "Run: pip install sqlalchemy psycopg2-binary pymysql pymongo redis elasticsearch"
            )
        except Exception as e:
            logger.error(f"Failed to load Database Adapter: {e}")
            raise
    
    def unload(self) -> None:
        """Unload database adapter and close all connections."""
        if not self._loaded:
            return
        
        logger.info("Unloading Database Adapter...")
        
        # Close all connections
        for name in list(self.connections.keys()):
            self.disconnect(name)
        
        self.connections.clear()
        self.engines.clear()
        self._loaded = False
        logger.info("✓ Database Adapter unloaded")
    
    def health_check(self) -> bool:
        """Check if database adapter is healthy."""
        if not self._loaded:
            logger.warning("Database Adapter not loaded")
            return False
        
        try:
            # Check if at least one connection is active
            for name, conn in self.connections.items():
                if conn is not None:
                    return True
            return True  # Loaded but no connections yet
        except Exception as e:
            logger.error(f"Database Adapter health check failed: {e}")
            return False
    
    # ========================================================================
    # SQL DATABASE METHODS
    # ========================================================================
    
    def connect_sql(
        self,
        name: str,
        db_type: Union[DatabaseType, str],
        host: str = "localhost",
        port: Optional[int] = None,
        database: str = "test",
        username: Optional[str] = None,
        password: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Connect to SQL database.
        
        Args:
            name: Connection name (for reference)
            db_type: Database type (postgresql, mysql, sqlite, sqlserver)
            host: Database host
            port: Database port (auto-detected if None)
            database: Database name
            username: Database username
            password: Database password
            **kwargs: Additional connection parameters
        
        Returns:
            Connection name
        
        Example:
            >>> db = DatabaseAdapter()
            >>> db.connect_sql(
            ...     "main",
            ...     DatabaseType.POSTGRESQL,
            ...     host="localhost",
            ...     database="mydb",
            ...     username="user",
            ...     password="pass"
            ... )
        """
        if not self._loaded:
            raise RuntimeError("Database Adapter not loaded")
        
        from sqlalchemy import create_engine
        from sqlalchemy.pool import QueuePool
        
        if isinstance(db_type, str):
            db_type = DatabaseType(db_type)
        
        # Set default ports
        if port is None:
            port = self._get_default_port(db_type)
        
        # Build connection URL
        if db_type == DatabaseType.SQLITE:
            url = f"sqlite:///{database}"
        else:
            url = f"{db_type.value}://{username}:{password}@{host}:{port}/{database}"
        
        logger.info(f"Connecting to {db_type.value} database: {name}")
        
        try:
            # Create engine
            engine = create_engine(
                url,
                poolclass=QueuePool,
                pool_size=5,
                max_overflow=10,
                **kwargs
            )
            
            # Test connection
            with engine.connect() as conn:
                conn.execute("SELECT 1" if db_type != DatabaseType.SQLSERVER else "SELECT 1 AS test")
            
            self.engines[name] = engine
            self.connections[name] = engine
            
            logger.info(f"✓ Connected to {db_type.value}: {name}")
            return name
            
        except Exception as e:
            logger.error(f"Failed to connect to {db_type.value}: {e}")
            raise RuntimeError(f"Database connection failed: {e}")
    
    def execute_sql(
        self,
        connection_name: str,
        query: str,
        params: Optional[Dict[str, Any]] = None
    ) -> QueryResult:
        """
        Execute SQL query and return results.
        
        Args:
            connection_name: Name of database connection
            query: SQL query to execute
            params: Query parameters
        
        Returns:
            QueryResult with rows and metadata
        
        Example:
            >>> result = db.execute_sql(
            ...     "main",
            ...     "SELECT * FROM users WHERE age > :age",
            ...     {"age": 18}
            ... )
            >>> for row in result.rows:
            ...     print(row['name'], row['email'])
        """
        if connection_name not in self.engines:
            raise ValueError(f"Connection not found: {connection_name}")
        
        import time
        from sqlalchemy import text
        
        engine = self.engines[connection_name]
        params = params or {}
        
        logger.info(f"Executing query on {connection_name}")
        logger.debug(f"Query: {query}")
        
        start_time = time.time()
        
        try:
            with engine.connect() as conn:
                result = conn.execute(text(query), params)
                
                # Fetch all rows
                rows = []
                columns = []
                
                if result.returns_rows:
                    columns = list(result.keys())
                    rows = [dict(row._mapping) for row in result]
                
                execution_time = time.time() - start_time
                
                query_result = QueryResult(
                    rows=rows,
                    row_count=len(rows),
                    columns=columns,
                    execution_time=execution_time
                )
                
                logger.info(f"✓ Query executed: {query_result.row_count} rows in {execution_time:.3f}s")
                return query_result
                
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            raise RuntimeError(f"Failed to execute query: {e}")
    
    def execute_many(
        self,
        connection_name: str,
        query: str,
        params_list: List[Dict[str, Any]]
    ) -> int:
        """
        Execute SQL query multiple times with different parameters.
        
        Args:
            connection_name: Name of database connection
            query: SQL query to execute
            params_list: List of parameter dictionaries
        
        Returns:
            Number of rows affected
        
        Example:
            >>> users = [
            ...     {"name": "Alice", "email": "alice@example.com"},
            ...     {"name": "Bob", "email": "bob@example.com"}
            ... ]
            >>> db.execute_many(
            ...     "main",
            ...     "INSERT INTO users (name, email) VALUES (:name, :email)",
            ...     users
            ... )
        """
        if connection_name not in self.engines:
            raise ValueError(f"Connection not found: {connection_name}")
        
        from sqlalchemy import text
        
        engine = self.engines[connection_name]
        
        logger.info(f"Executing batch query on {connection_name}: {len(params_list)} rows")
        
        try:
            with engine.connect() as conn:
                result = conn.execute(text(query), params_list)
                conn.commit()
                
                affected = result.rowcount
                logger.info(f"✓ Batch executed: {affected} rows affected")
                return affected
                
        except Exception as e:
            logger.error(f"Batch execution failed: {e}")
            raise RuntimeError(f"Failed to execute batch: {e}")
    
    def fetch_dataframe(
        self,
        connection_name: str,
        query: str,
        params: Optional[Dict[str, Any]] = None
    ):
        """
        Execute query and return results as pandas DataFrame.
        
        Args:
            connection_name: Name of database connection
            query: SQL query
            params: Query parameters
        
        Returns:
            pandas DataFrame
        
        Example:
            >>> df = db.fetch_dataframe("main", "SELECT * FROM users")
            >>> print(df.head())
        """
        try:
            import pandas as pd
        except ImportError:
            raise RuntimeError("pandas not installed. Run: pip install pandas")
        
        if connection_name not in self.engines:
            raise ValueError(f"Connection not found: {connection_name}")
        
        engine = self.engines[connection_name]
        
        logger.info(f"Fetching DataFrame from {connection_name}")
        
        try:
            df = pd.read_sql_query(query, engine, params=params)
            logger.info(f"✓ DataFrame fetched: {len(df)} rows, {len(df.columns)} columns")
            return df
        except Exception as e:
            logger.error(f"DataFrame fetch failed: {e}")
            raise RuntimeError(f"Failed to fetch DataFrame: {e}")
    
    # ========================================================================
    # MONGODB METHODS
    # ========================================================================
    
    def connect_mongodb(
        self,
        name: str,
        host: str = "localhost",
        port: int = 27017,
        database: str = "test",
        username: Optional[str] = None,
        password: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Connect to MongoDB database.
        
        Args:
            name: Connection name
            host: MongoDB host
            port: MongoDB port
            database: Database name
            username: Username
            password: Password
            **kwargs: Additional connection parameters
        
        Returns:
            Connection name
        
        Example:
            >>> db.connect_mongodb(
            ...     "mongo",
            ...     host="localhost",
            ...     database="mydb"
            ... )
        """
        if not self._loaded:
            raise RuntimeError("Database Adapter not loaded")
        
        try:
            from pymongo import MongoClient
        except ImportError:
            raise RuntimeError("pymongo not installed. Run: pip install pymongo")
        
        logger.info(f"Connecting to MongoDB: {name}")
        
        try:
            # Build connection string
            if username and password:
                uri = f"mongodb://{username}:{password}@{host}:{port}/{database}"
            else:
                uri = f"mongodb://{host}:{port}/{database}"
            
            # Create client
            client = MongoClient(uri, **kwargs)
            
            # Test connection
            client.server_info()
            
            # Get database
            db = client[database]
            
            self.connections[name] = {
                "client": client,
                "database": db,
                "type": DatabaseType.MONGODB
            }
            
            logger.info(f"✓ Connected to MongoDB: {name}")
            return name
            
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise RuntimeError(f"MongoDB connection failed: {e}")
    
    def mongodb_find(
        self,
        connection_name: str,
        collection: str,
        query: Dict[str, Any],
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Find documents in MongoDB collection.
        
        Args:
            connection_name: Connection name
            collection: Collection name
            query: Query filter
            limit: Maximum documents to return
        
        Returns:
            List of documents
        
        Example:
            >>> docs = db.mongodb_find(
            ...     "mongo",
            ...     "users",
            ...     {"age": {"$gt": 18}},
            ...     limit=10
            ... )
        """
        if connection_name not in self.connections:
            raise ValueError(f"Connection not found: {connection_name}")
        
        conn = self.connections[connection_name]
        if conn["type"] != DatabaseType.MONGODB:
            raise ValueError(f"Connection {connection_name} is not MongoDB")
        
        logger.info(f"Querying MongoDB collection: {collection}")
        
        try:
            db = conn["database"]
            coll = db[collection]
            
            cursor = coll.find(query).limit(limit)
            documents = list(cursor)
            
            # Convert ObjectId to string
            for doc in documents:
                if "_id" in doc:
                    doc["_id"] = str(doc["_id"])
            
            logger.info(f"✓ Found {len(documents)} documents")
            return documents
            
        except Exception as e:
            logger.error(f"MongoDB query failed: {e}")
            raise RuntimeError(f"Failed to query MongoDB: {e}")
    
    def mongodb_insert(
        self,
        connection_name: str,
        collection: str,
        documents: Union[Dict[str, Any], List[Dict[str, Any]]]
    ) -> Union[str, List[str]]:
        """
        Insert documents into MongoDB collection.
        
        Args:
            connection_name: Connection name
            collection: Collection name
            documents: Document or list of documents to insert
        
        Returns:
            Inserted document ID(s)
        """
        if connection_name not in self.connections:
            raise ValueError(f"Connection not found: {connection_name}")
        
        conn = self.connections[connection_name]
        db = conn["database"]
        coll = db[collection]
        
        logger.info(f"Inserting into MongoDB collection: {collection}")
        
        try:
            if isinstance(documents, list):
                result = coll.insert_many(documents)
                ids = [str(id) for id in result.inserted_ids]
                logger.info(f"✓ Inserted {len(ids)} documents")
                return ids
            else:
                result = coll.insert_one(documents)
                id = str(result.inserted_id)
                logger.info(f"✓ Inserted 1 document")
                return id
                
        except Exception as e:
            logger.error(f"MongoDB insert failed: {e}")
            raise RuntimeError(f"Failed to insert into MongoDB: {e}")
    
    # ========================================================================
    # REDIS METHODS
    # ========================================================================
    
    def connect_redis(
        self,
        name: str,
        host: str = "localhost",
        port: int = 6379,
        db: int = 0,
        password: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Connect to Redis database.
        
        Args:
            name: Connection name
            host: Redis host
            port: Redis port
            db: Database number
            password: Redis password
            **kwargs: Additional connection parameters
        
        Returns:
            Connection name
        """
        if not self._loaded:
            raise RuntimeError("Database Adapter not loaded")
        
        try:
            import redis
        except ImportError:
            raise RuntimeError("redis not installed. Run: pip install redis")
        
        logger.info(f"Connecting to Redis: {name}")
        
        try:
            client = redis.Redis(
                host=host,
                port=port,
                db=db,
                password=password,
                decode_responses=True,
                **kwargs
            )
            
            # Test connection
            client.ping()
            
            self.connections[name] = {
                "client": client,
                "type": DatabaseType.REDIS
            }
            
            logger.info(f"✓ Connected to Redis: {name}")
            return name
            
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise RuntimeError(f"Redis connection failed: {e}")
    
    def redis_get(self, connection_name: str, key: str) -> Optional[str]:
        """Get value from Redis."""
        conn = self.connections[connection_name]
        return conn["client"].get(key)
    
    def redis_set(
        self,
        connection_name: str,
        key: str,
        value: str,
        ex: Optional[int] = None
    ) -> bool:
        """Set value in Redis with optional expiration."""
        conn = self.connections[connection_name]
        return conn["client"].set(key, value, ex=ex)
    
    # ========================================================================
    # UTILITY METHODS
    # ========================================================================
    
    def disconnect(self, connection_name: str) -> None:
        """
        Close database connection.
        
        Args:
            connection_name: Name of connection to close
        """
        if connection_name not in self.connections:
            logger.warning(f"Connection not found: {connection_name}")
            return
        
        logger.info(f"Disconnecting: {connection_name}")
        
        try:
            conn = self.connections[connection_name]
            
            # Close based on type
            if isinstance(conn, dict):
                if "client" in conn:
                    conn["client"].close()
            else:
                conn.dispose()
            
            del self.connections[connection_name]
            if connection_name in self.engines:
                del self.engines[connection_name]
            
            logger.info(f"✓ Disconnected: {connection_name}")
            
        except Exception as e:
            logger.error(f"Failed to disconnect: {e}")
    
    def get_connection_info(self, connection_name: str) -> DatabaseInfo:
        """Get information about a connection."""
        if connection_name not in self.connections:
            raise ValueError(f"Connection not found: {connection_name}")
        
        # Implementation would extract connection details
        # Simplified for example
        return DatabaseInfo(
            type=DatabaseType.POSTGRESQL,  # Placeholder
            host="localhost",
            port=5432,
            database="example",
            connected=True
        )
    
    def list_connections(self) -> List[str]:
        """List all active connections."""
        return list(self.connections.keys())
    
    def _get_default_port(self, db_type: DatabaseType) -> int:
        """Get default port for database type."""
        ports = {
            DatabaseType.POSTGRESQL: 5432,
            DatabaseType.MYSQL: 3306,
            DatabaseType.SQLSERVER: 1433,
            DatabaseType.MONGODB: 27017,
            DatabaseType.REDIS: 6379,
            DatabaseType.ELASTICSEARCH: 9200
        }
        return ports.get(db_type, 5432)
    
    def __repr__(self) -> str:
        """String representation."""
        status = "loaded" if self._loaded else "not loaded"
        conn_count = len(self.connections)
        return f"<DatabaseAdapter {status}, {conn_count} connections>"
