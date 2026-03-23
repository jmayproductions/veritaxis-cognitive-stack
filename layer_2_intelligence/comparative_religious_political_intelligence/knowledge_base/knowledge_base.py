"""
RAG Knowledge Base for Comparative Religious-Political Intelligence.

Indexes and searches Weber's 'Religion of China' logic systems and schemas.
"""

import json
import re
from pathlib import Path
from typing import List, Dict, Optional
from ..schemas import KnowledgeEntry


class ReligiousPoliticalKnowledgeBase:
    """RAG system for comparative religious-political analysis"""
    
    def __init__(self):
        self.entries: List[KnowledgeEntry] = []
        self.indexed = False
        
    def load_from_file(self, filepath: str) -> int:
        """
        Parse religion.md and extract logic systems, schemas, algorithms.
        
        Returns number of entries indexed.
        """
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"Knowledge file not found: {filepath}")
            
        content = path.read_text(encoding='utf-8')
        
        # Extract chapters and their content
        chapter_pattern = r'(?:🧠|##+)\s*CHAPTER\s+(\d+)[:\s]+(.*?)(?=(?:🧠|##+)\s*CHAPTER|\Z)'
        chapters = re.findall(chapter_pattern, content, re.DOTALL | re.IGNORECASE)
        
        entry_count = 0
        
        for chapter_num_str, chapter_content in chapters:
            chapter_num = int(chapter_num_str)
            entry_count += self._extract_chapter_entries(chapter_num, chapter_content)
        
        # Also extract JSON logic systems from the abusing_religion section
        json_pattern = r'```json\s*\n({.*?"type":\s*"(?:logic_system|schema|fx_chain)".*?})\s*\n```'
        json_entries = re.findall(json_pattern, content, re.DOTALL)
        
        for json_str in json_entries:
            try:
                data = json.loads(json_str)
                if data.get('doc_id') == 'abusing_religion':
                    entry_count += self._extract_json_entry(data)
            except json.JSONDecodeError:
                continue
        
        self.indexed = True
        return entry_count
    
    def _extract_chapter_entries(self, chapter: int, content: str) -> int:
        """Extract logic systems, schemas, algorithms from chapter content"""
        count = 0
        
        # Pattern for logic systems
        logic_patterns = [
            (r'(?:##\s+)?(?:LOGIC SYSTEM|Logic System)[:\s]+(.*?)(?=\n(?:##|###|\Z))', 'logic_system'),
            (r'(?:##\s+)?(?:SCHEMA|Schema)[:\s]+(.*?)(?=\n(?:##|###|\Z))', 'schema'),
            (r'(?:##\s+)?(?:ALGORITHM|Algorithm)[:\s]+(.*?)(?=\n(?:##|###|\Z))', 'algorithm'),
        ]
        
        for pattern, logic_type in logic_patterns:
            matches = re.findall(pattern, content, re.DOTALL | re.IGNORECASE)
            for match in matches:
                title_match = re.search(r'^([^\n]+)', match.strip())
                title = title_match.group(1) if title_match else f"Chapter {chapter} {logic_type}"
                
                # Determine domain
                domain = self._determine_domain(match)
                
                # Extract tags
                tags = self._extract_tags(match)
                
                entry = KnowledgeEntry(
                    entry_id=f"ch{chapter}_{logic_type}_{count}",
                    chapter=chapter,
                    logic_type=logic_type,
                    title=title[:200],
                    content=match[:2000],
                    tags=tags,
                    domain=domain
                )
                self.entries.append(entry)
                count += 1
        
        return count
    
    def _extract_json_entry(self, data: Dict) -> int:
        """Extract entry from JSON format (moral panic section)"""
        entry = KnowledgeEntry(
            entry_id=data.get('id', f"json_{len(self.entries)}"),
            chapter=13,  # Assign to chapter 13 for organization
            logic_type=data.get('type', 'logic_system'),
            title=data.get('title', 'Untitled'),
            content=data.get('text', ''),
            tags=data.get('tags', []),
            domain='moral_panic'
        )
        self.entries.append(entry)
        return 1
    
    def _determine_domain(self, content: str) -> str:
        """Determine domain from content keywords"""
        content_lower = content.lower()
        
        if any(word in content_lower for word in ['confucian', 'literati', 'junzi', 'propriety', 'ritual']):
            return 'confucianism'
        elif any(word in content_lower for word in ['taoist', 'taoism', 'magic', 'alchemy']):
            return 'taoism'
        elif any(word in content_lower for word in ['bureaucra', 'office', 'official', 'prebend']):
            return 'bureaucracy'
        elif any(word in content_lower for word in ['tax', 'corvée', 'corvee', 'revenue', 'tribute']):
            return 'taxation'
        elif any(word in content_lower for word in ['heresy', 'sect', 'orthodox', 'heterodox']):
            return 'heresy_control'
        elif any(word in content_lower for word in ['panic', 'satanic', 'islamophob', 'polygamy', 'folk devil']):
            return 'moral_panic'
        else:
            return 'comparative_religion'
    
    def _extract_tags(self, content: str) -> List[str]:
        """Extract relevant tags from content"""
        tags = []
        tag_patterns = {
            'bureaucracy': r'\b(?:bureaucra|office|official|mandarin)\w*',
            'taxation': r'\b(?:tax|corvée|corvee|revenue|tribute)\w*',
            'ritual': r'\b(?:ritual|ceremony|propriety|li)\w*',
            'ethics': r'\b(?:ethic|moral|virtue)\w*',
            'orthodoxy': r'\b(?:orthodox|heterodox|heresy)\w*',
            'comparison': r'\b(?:compar|versus|vs\.?|differ)\w*',
            'weber': r'\b(?:weber|rationalization)\w*',
        }
        
        content_lower = content.lower()
        for tag, pattern in tag_patterns.items():
            if re.search(pattern, content_lower):
                tags.append(tag)
        
        return list(set(tags))[:10]  # Max 10 tags
    
    def search(self, query: str, domain: Optional[str] = None, 
               chapter: Optional[int] = None, top_k: int = 5) -> List[KnowledgeEntry]:
        """
        Semantic search through knowledge base.
        
        Args:
            query: Search query
            domain: Filter by domain (optional)
            chapter: Filter by chapter (optional)
            top_k: Number of results to return
            
        Returns:
            List of matching KnowledgeEntry objects
        """
        if not self.indexed:
            return []
        
        query_lower = query.lower()
        query_words = set(re.findall(r'\w+', query_lower))
        
        results = []
        for entry in self.entries:
            # Apply filters
            if domain and entry.domain != domain:
                continue
            if chapter and entry.chapter != chapter:
                continue
            
            # Calculate relevance score
            content_lower = entry.content.lower()
            title_lower = entry.title.lower()
            
            # Exact phrase match bonus
            score = 0.0
            if query_lower in title_lower:
                score += 5.0
            if query_lower in content_lower:
                score += 3.0
            
            # Word overlap scoring
            content_words = set(re.findall(r'\w+', content_lower))
            title_words = set(re.findall(r'\w+', title_lower))
            
            title_overlap = len(query_words & title_words)
            content_overlap = len(query_words & content_words)
            
            score += title_overlap * 2.0
            score += content_overlap * 0.5
            
            # Tag matching bonus
            tag_overlap = len(query_words & set([t.lower() for t in entry.tags]))
            score += tag_overlap * 1.5
            
            if score > 0:
                results.append((score, entry))
        
        # Sort by score and return top_k
        results.sort(key=lambda x: x[0], reverse=True)
        return [entry for score, entry in results[:top_k]]
    
    def get_by_chapter(self, chapter: int) -> List[KnowledgeEntry]:
        """Get all entries for a specific chapter"""
        return [e for e in self.entries if e.chapter == chapter]
    
    def get_by_domain(self, domain: str) -> List[KnowledgeEntry]:
        """Get all entries for a specific domain"""
        return [e for e in self.entries if e.domain == domain]
    
    def get_by_logic_type(self, logic_type: str) -> List[KnowledgeEntry]:
        """Get all entries of a specific type"""
        return [e for e in self.entries if e.logic_type == logic_type]
    
    def get_statistics(self) -> Dict[str, any]:
        """Get knowledge base statistics"""
        if not self.indexed:
            return {}
        
        domains = {}
        chapters = {}
        logic_types = {}
        
        for entry in self.entries:
            domains[entry.domain] = domains.get(entry.domain, 0) + 1
            chapters[entry.chapter] = chapters.get(entry.chapter, 0) + 1
            logic_types[entry.logic_type] = logic_types.get(entry.logic_type, 0) + 1
        
        return {
            'total_entries': len(self.entries),
            'domains': domains,
            'chapters': chapters,
            'logic_types': logic_types,
            'indexed': self.indexed
        }
