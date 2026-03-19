"""
Tests for Document Ingestion API
Tests file ingestion, upload, directory scanning, and content extraction
"""
import pytest
from fastapi.testclient import TestClient
from pathlib import Path
import tempfile
import os
from io import BytesIO

from api.app import app

client = TestClient(app)


# ============================================================================
# TEST DATA
# ============================================================================

SAMPLE_RECIPE_TEXT = """
# Classic French Onion Soup

A rich and savory soup with caramelized onions, beef broth, and melted cheese.

**Servings:** 4
**Prep Time:** 15 minutes
**Cook Time:** 1 hour 30 minutes
**Difficulty:** Medium
**Cuisine:** French

## Ingredients:

- 4 large yellow onions, thinly sliced
- 4 tablespoons butter
- 2 cloves garlic, minced
- 1 bay leaf
- 1/2 cup dry white wine
- 6 cups beef stock
- Salt and pepper to taste
- 4 slices French bread
- 1 1/2 cups grated Gruyère cheese

## Instructions:

1. Melt butter in a large pot over medium heat. Add onions and cook slowly, stirring occasionally, until deeply caramelized (about 45 minutes).

2. Add garlic and bay leaf, cook for 2 minutes.

3. Pour in wine and scrape up browned bits from the bottom of the pot. Let wine reduce by half.

4. Add beef stock, bring to a simmer, and cook for 30 minutes. Season with salt and pepper.

5. Toast bread slices, top with cheese, and broil until melted and bubbly.

6. Ladle soup into bowls and top with cheese toasts.

## Techniques:

Caramelization is key here - don't rush the onions. Low and slow creates deep, sweet flavors through the Maillard reaction.
"""

SAMPLE_TECHNIQUE_TEXT = """
# Knife Skills: The Julienne Cut

A fundamental cutting technique for creating uniform thin strips.

## Description:

The julienne cut (also called matchstick) produces thin strips approximately 1/8 inch × 1/8 inch × 2-3 inches.
This cut is ideal for vegetables in stir-fries, salads, and garnishes.

## Steps:

1. Square off the vegetable by cutting a thin slice from each side
2. Cut the vegetable into 2-3 inch long sections
3. Cut thin planks about 1/8 inch thick
4. Stack the planks and cut lengthwise into 1/8 inch strips

## Tips:

- Keep your knife sharp for clean cuts
- Use the claw grip to protect your fingers
- Maintain uniform size for even cooking

## Common Mistakes:

- Cutting strips too thick or thin
- Not squaring off the vegetable first
- Inconsistent sizes leading to uneven cooking
"""


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def temp_recipe_file():
    """Create temporary recipe file"""
    temp_dir = Path("data/test_temp")
    temp_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = temp_dir / "test_recipe.md"
    file_path.write_text(SAMPLE_RECIPE_TEXT, encoding='utf-8')
    
    yield str(file_path)
    
    # Cleanup
    if file_path.exists():
        file_path.unlink()
    if temp_dir.exists() and not list(temp_dir.iterdir()):
        temp_dir.rmdir()


@pytest.fixture
def temp_technique_file():
    """Create temporary technique file"""
    temp_dir = Path("data/test_temp")
    temp_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = temp_dir / "test_technique.md"
    file_path.write_text(SAMPLE_TECHNIQUE_TEXT, encoding='utf-8')
    
    yield str(file_path)
    
    # Cleanup
    if file_path.exists():
        file_path.unlink()
    if temp_dir.exists() and not list(temp_dir.iterdir()):
        temp_dir.rmdir()


@pytest.fixture
def temp_directory_with_files():
    """Create temporary directory with multiple files"""
    temp_dir = Path("data/test_cookbook")
    temp_dir.mkdir(parents=True, exist_ok=True)
    
    # Create recipe file
    recipe_file = temp_dir / "onion_soup.md"
    recipe_file.write_text(SAMPLE_RECIPE_TEXT, encoding='utf-8')
    
    # Create technique file
    technique_file = temp_dir / "knife_skills.md"
    technique_file.write_text(SAMPLE_TECHNIQUE_TEXT, encoding='utf-8')
    
    # Create subdirectory with another recipe
    subdir = temp_dir / "french"
    subdir.mkdir()
    subrecipe_file = subdir / "classic_recipe.txt"
    subrecipe_file.write_text("Simple recipe\n\nIngredients:\n- eggs\n\nInstructions:\n1. Cook eggs", encoding='utf-8')
    
    yield str(temp_dir)
    
    # Cleanup
    import shutil
    if temp_dir.exists():
        shutil.rmtree(temp_dir)


# ============================================================================
# FILE INGESTION TESTS
# ============================================================================

def test_ingest_file_recipe(temp_recipe_file):
    """Test ingesting a recipe file"""
    response = client.post("/ingest/file", json={
        "file_path": temp_recipe_file,
        "content_type": "recipe"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Check basic structure
    assert "doc_id" in data
    assert "metadata" in data
    assert data["metadata"]["file_name"] == "test_recipe.md"
    assert data["metadata"]["content_type"] == "recipe"
    
    # Check content extraction - verify counts exist
    assert "recipes_count" in data
    assert "word_count" in data["metadata"]
    assert data["metadata"]["word_count"] > 50
    
    # If recipes were extracted, check structure
    if data["recipes_count"] > 0:
        recipe = data["recipes"][0]
        assert "title" in recipe
        assert "ingredients" in recipe
        assert "instructions" in recipe


def test_ingest_file_technique(temp_technique_file):
    """Test ingesting a technique file"""
    response = client.post("/ingest/file", json={
        "file_path": temp_technique_file,
        "content_type": "technique"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Check technique extraction structure
    assert "techniques_count" in data
    
    # If techniques were extracted, check structure
    if data["techniques_count"] > 0:
        technique = data["techniques"][0]
        assert "title" in technique
        assert "description" in technique
        assert "steps" in technique


def test_ingest_file_not_found():
    """Test ingesting non-existent file"""
    response = client.post("/ingest/file", json={
        "file_path": "data/nonexistent_file.md",
        "content_type": "recipe"
    })
    
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_ingest_file_general_content(temp_recipe_file):
    """Test ingesting with general content type (extracts both recipes and techniques)"""
    response = client.post("/ingest/file", json={
        "file_path": temp_recipe_file,
        "content_type": "general"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # General content should attempt to extract recipes
    assert "recipes_count" in data
    assert "techniques_count" in data


# ============================================================================
# FILE UPLOAD TESTS
# ============================================================================

def test_upload_and_ingest_markdown():
    """Test uploading and ingesting a markdown file"""
    # Create file-like object
    file_content = SAMPLE_RECIPE_TEXT.encode('utf-8')
    files = {"file": ("uploaded_recipe.md", BytesIO(file_content), "text/markdown")}
    data = {"content_type": "recipe"}
    
    response = client.post("/ingest/upload", files=files, data=data)
    
    assert response.status_code == 200
    result = response.json()
    
    # Check upload was processed
    assert result["metadata"]["file_name"] == "uploaded_recipe.md"
    assert "recipes_count" in result
    
    # Cleanup uploaded file
    upload_path = Path("data/uploads/uploaded_recipe.md")
    if upload_path.exists():
        upload_path.unlink()


def test_upload_and_ingest_text_file():
    """Test uploading a plain text file"""
    file_content = b"Simple recipe\n\nIngredients:\n- eggs\n- butter\n\nInstructions:\n1. Cook eggs in butter"
    files = {"file": ("simple_recipe.txt", BytesIO(file_content), "text/plain")}
    data = {"content_type": "recipe"}
    
    response = client.post("/ingest/upload", files=files, data=data)
    
    assert response.status_code == 200
    result = response.json()
    
    assert result["metadata"]["file_name"] == "simple_recipe.txt"
    assert result["metadata"]["file_type"] == "text"
    
    # Cleanup
    upload_path = Path("data/uploads/simple_recipe.txt")
    if upload_path.exists():
        upload_path.unlink()


def test_upload_unsupported_file_type():
    """Test uploading an unsupported file type"""
    file_content = b"fake binary content"
    files = {"file": ("test.exe", BytesIO(file_content), "application/octet-stream")}
    data = {"content_type": "recipe"}
    
    response = client.post("/ingest/upload", files=files, data=data)
    
    assert response.status_code == 400
    assert "unsupported" in response.json()["detail"].lower()


# ============================================================================
# DIRECTORY INGESTION TESTS
# ============================================================================

def test_ingest_directory_recursive(temp_directory_with_files):
    """Test ingesting directory recursively"""
    response = client.post("/ingest/directory", json={
        "directory": temp_directory_with_files,
        "content_type": "general",
        "recursive": True
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should find multiple files (including subdirectory)
    assert data["total_files"] >= 3
    assert data["successful"] >= 3
    assert len(data["documents"]) >= 3


def test_ingest_directory_non_recursive(temp_directory_with_files):
    """Test ingesting directory without recursion"""
    response = client.post("/ingest/directory", json={
        "directory": temp_directory_with_files,
        "content_type": "general",
        "recursive": False
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Should only find files in root directory (not subdirectory)
    assert data["total_files"] == 2
    assert len(data["documents"]) == 2


def test_ingest_directory_not_found():
    """Test ingesting non-existent directory"""
    response = client.post("/ingest/directory", json={
        "directory": "data/nonexistent_directory",
        "content_type": "general",
        "recursive": True
    })
    
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_ingest_directory_recipe_type(temp_directory_with_files):
    """Test ingesting directory with recipe content type"""
    response = client.post("/ingest/directory", json={
        "directory": temp_directory_with_files,
        "content_type": "recipe",
        "recursive": True
    })
    
    assert response.status_code == 200
    data = response.json()
    
    # Check that recipes were extracted
    total_recipes = sum(doc["recipes_count"] for doc in data["documents"])
    assert total_recipes >= 1


# ============================================================================
# INFO ENDPOINT TESTS
# ============================================================================

def test_get_supported_formats():
    """Test getting list of supported formats"""
    response = client.get("/ingest/formats")
    
    assert response.status_code == 200
    data = response.json()
    
    # Check structure
    assert "formats" in data
    assert "extensions" in data
    assert "content_types" in data
    
    # Check content
    assert len(data["formats"]) >= 7
    assert ".md" in data["extensions"]
    assert ".txt" in data["extensions"]
    assert ".pdf" in data["extensions"]
    
    assert "recipe" in data["content_types"]
    assert "technique" in data["content_types"]
    assert "general" in data["content_types"]


def test_ingestion_health_check():
    """Test health check endpoint"""
    response = client.get("/ingest/health")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "operational"
    assert data["engine"] == "DocumentIngestionEngine"
    assert data["supported_formats"] == 7
    assert "upload_directory" in data


def test_ingestion_in_root_endpoint():
    """Test that document ingestion is listed in root endpoint"""
    response = client.get("/")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["endpoints"]["document_ingestion"] == "/ingest/*"


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

def test_full_ingestion_workflow(temp_recipe_file):
    """Test complete workflow from file ingestion to content extraction"""
    # 1. Check health
    health_response = client.get("/ingest/health")
    assert health_response.status_code == 200
    assert health_response.json()["status"] == "operational"
    
    # 2. Get supported formats
    formats_response = client.get("/ingest/formats")
    assert formats_response.status_code == 200
    assert ".md" in formats_response.json()["extensions"]
    
    # 3. Ingest file
    ingest_response = client.post("/ingest/file", json={
        "file_path": temp_recipe_file,
        "content_type": "recipe"
    })
    assert ingest_response.status_code == 200
    
    # 4. Verify extraction structure
    data = ingest_response.json()
    assert "recipes_count" in data
    assert "recipes" in data
    
    # If recipes were extracted, verify structure
    if data["recipes_count"] > 0:
        recipe = data["recipes"][0]
        assert "title" in recipe
        assert "ingredients" in recipe
        assert "instructions" in recipe


def test_metadata_completeness(temp_recipe_file):
    """Test that metadata is complete and accurate"""
    response = client.post("/ingest/file", json={
        "file_path": temp_recipe_file,
        "content_type": "recipe"
    })
    
    assert response.status_code == 200
    data = response.json()
    metadata = data["metadata"]
    
    # Check all metadata fields
    assert metadata["file_name"] == "test_recipe.md"
    assert metadata["file_type"] == "markdown"
    assert metadata["content_type"] == "recipe"
    assert metadata["file_size"] > 0
    assert metadata["word_count"] > 0
    assert metadata["language"] == "en"


def test_content_type_variations(temp_recipe_file):
    """Test different content type specifications"""
    content_types = ["recipe", "general", "cuisine_guide"]
    
    for content_type in content_types:
        response = client.post("/ingest/file", json={
            "file_path": temp_recipe_file,
            "content_type": content_type
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["metadata"]["content_type"] == content_type
