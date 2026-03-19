from ingest_manager import BatchIngestionManager

m = BatchIngestionManager()
stats = m.tracker.get_stats()

print("="*60)
print("INGESTION COMPLETE!")
print("="*60)
print(f"Total Files: {stats['total_files']}")
print(f"Successful: {stats['successful']}")
print(f"Failed: {stats['failed']}")
print(f"Total Techniques: {stats['total_techniques']}")
print(f"Total Recipes: {stats['total_recipes']}")
print(f"Total Chunks: {stats['total_chunks']}")
print("="*60)
