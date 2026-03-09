#!/usr/bin/env python3
"""
PKB RAG - Personal Knowledge Base with RAG
MVP Implementation
"""

import os
import sys
import json
import yaml
from pathlib import Path
from typing import List, Dict, Any, Optional
import hashlib
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# ChromaDB for vector storage
import chromadb

# Coze for embeddings (via HTTP API)
import urllib.request
import urllib.error

class PKBConfig:
    """Configuration manager"""
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self.config = self._load_or_create()
    
    def _load_or_create(self) -> Dict:
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r') as f:
                return yaml.safe_load(f)
        
        default_config = {
            'embedding': {
                'model': 'embedding-3',
                'dimensions': 1024,
                'provider': 'coze'
            },
            'chunking': {
                'size': 512,
                'overlap': 50
            },
            'storage': {
                'chroma_path': './embeddings/chroma',
                'collection_name': 'knowledge_base'
            },
            'watch_paths': ['./documents', '../memory']
        }
        
        with open(self.config_path, 'w') as f:
            yaml.dump(default_config, f)
        
        return default_config
    
    def get(self, key: str, default=None):
        return self.config.get(key, default)

class DocumentChunker:
    """Simple text chunker"""
    
    def __init__(self, chunk_size: int = 512, overlap: int = 50):
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def chunk_text(self, text: str) -> List[Dict[str, Any]]:
        """Split text into overlapping chunks"""
        chunks = []
        start = 0
        chunk_id = 0
        
        while start < len(text):
            end = start + self.chunk_size
            chunk_text = text[start:end]
            
            # Find natural break point
            if end < len(text):
                # Try to break at sentence end
                last_period = chunk_text.rfind('.')
                last_newline = chunk_text.rfind('\n')
                break_point = max(last_period, last_newline)
                if break_point > self.chunk_size * 0.5:
                    end = start + break_point + 1
                    chunk_text = text[start:end]
            
            chunks.append({
                'id': chunk_id,
                'text': chunk_text.strip(),
                'start': start,
                'end': end
            })
            
            chunk_id += 1
            start = end - self.overlap
        
        return chunks

class PKBStore:
    """Vector store using ChromaDB"""
    
    def __init__(self, config: PKBConfig):
        self.config = config
        self.chroma_path = config.get('storage', {}).get('chroma_path', './embeddings/chroma')
        self.collection_name = config.get('storage', {}).get('collection_name', 'knowledge_base')
        
        # Initialize ChromaDB (new API)
        self.client = chromadb.PersistentClient(path=self.chroma_path)
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )
    
    def add_documents(self, documents: List[Dict[str, Any]], embeddings: List[List[float]]):
        """Add documents with embeddings"""
        ids = [doc['id'] for doc in documents]
        texts = [doc['text'] for doc in documents]
        metadatas = [{
            'source': doc.get('source', 'unknown'),
            'chunk_index': doc.get('chunk_index', 0),
            'timestamp': doc.get('timestamp', datetime.now().isoformat())
        } for doc in documents]
        
        self.collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas
        )
    
    def query(self, query_embedding: List[float], n_results: int = 5) -> Dict[str, Any]:
        """Query similar documents"""
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        return results
    
    def get_stats(self) -> Dict[str, Any]:
        """Get collection statistics"""
        count = self.collection.count()
        return {
            'total_documents': count,
            'collection_name': self.collection_name
        }

class SimpleEmbedder:
    """Simple local embedding using word hashing (no external API required)"""
    
    def __init__(self, dimensions: int = 384):
        self.dimensions = dimensions
        # Common English/Chinese stop words to reduce noise
        self.stop_words = set(['the', 'a', 'an', 'is', 'are', 'was', 'were', '的', '了', '和', '在'])
    
    def _hash_token(self, token: str) -> List[float]:
        """Hash a token to a fixed-size vector using multiple hash functions"""
        import hashlib
        import struct
        
        # Use multiple hash functions for better distribution
        hashes = []
        for i in range(4):
            # Create different hash inputs
            hash_input = f"{i}:{token}".encode('utf-8')
            hash_bytes = hashlib.md5(hash_input).digest()
            
            # Convert bytes to floats
            for j in range(0, len(hash_bytes), 4):
                if len(hashes) < self.dimensions:
                    # Normalize to [-1, 1]
                    val = struct.unpack('i', hash_bytes[j:j+4])[0] / 2**31
                    hashes.append(val)
        
        # Pad if necessary
        while len(hashes) < self.dimensions:
            hashes.append(0.0)
        
        return hashes[:self.dimensions]
    
    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization"""
        import re
        # Split on non-alphanumeric characters
        tokens = re.findall(r'\b\w+\b', text.lower())
        # Filter stop words and short tokens
        return [t for t in tokens if t not in self.stop_words and len(t) > 2]
    
    def create_embedding(self, text: str) -> Optional[List[float]]:
        """Create embedding by averaging token hashes"""
        tokens = self._tokenize(text)
        
        if not tokens:
            # Return zero vector for empty text
            return [0.0] * self.dimensions
        
        # Average hash vectors of all tokens
        vectors = [self._hash_token(token) for token in tokens]
        avg_vector = [sum(v[i] for v in vectors) / len(vectors) for i in range(self.dimensions)]
        
        # Normalize to unit length
        import math
        norm = math.sqrt(sum(x * x for x in avg_vector))
        if norm > 0:
            avg_vector = [x / norm for x in avg_vector]
        
        return avg_vector


class PKB:
    """Main PKB class"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config = PKBConfig(config_path)
        self.store = PKBStore(self.config)
        self.chunker = DocumentChunker(
            chunk_size=self.config.get('chunking', {}).get('size', 512),
            overlap=self.config.get('chunking', {}).get('overlap', 50)
        )
        
        # Use local simple embedder (no API key required)
        self.embedder = SimpleEmbedder(dimensions=384)
    
    def _generate_embedding(self, text: str) -> Optional[List[float]]:
        """Generate embedding for text using local embedder"""
        try:
            return self.embedder.create_embedding(text)
        except Exception as e:
            print(f"Error generating embedding: {e}")
            return None
    
    def index_file(self, file_path: str) -> bool:
        """Index a single file"""
        path = Path(file_path)
        
        if not path.exists():
            print(f"File not found: {file_path}")
            return False
        
        # Read file
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            print(f"Error reading file: {e}")
            return False
        
        # Generate document ID
        doc_hash = hashlib.md5(content.encode()).hexdigest()[:12]
        
        # Chunk text
        chunks = self.chunker.chunk_text(content)
        
        # Prepare documents
        documents = []
        embeddings = []
        
        for chunk in chunks:
            doc_id = f"{path.stem}_{doc_hash}_{chunk['id']}"
            
            # Generate embedding
            embedding = self._generate_embedding(chunk['text'])
            if embedding:
                documents.append({
                    'id': doc_id,
                    'text': chunk['text'],
                    'source': str(path),
                    'chunk_index': chunk['id'],
                    'timestamp': datetime.now().isoformat()
                })
                embeddings.append(embedding)
        
        # Add to store
        if documents:
            self.store.add_documents(documents, embeddings)
            print(f"Indexed {len(documents)} chunks from {path.name}")
            return True
        
        return False
    
    def index_directory(self, dir_path: str, pattern: str = "*.md") -> int:
        """Index all files in directory matching pattern"""
        path = Path(dir_path)
        if not path.exists():
            print(f"Directory not found: {dir_path}")
            return 0
        
        files = list(path.glob(pattern))
        count = 0
        
        for file_path in files:
            if self.index_file(str(file_path)):
                count += 1
        
        print(f"Indexed {count} files from {dir_path}")
        return count
    
    def query(self, query_text: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Query the knowledge base"""
        # Generate query embedding
        query_embedding = self._generate_embedding(query_text)
        
        if not query_embedding:
            return []
        
        # Search
        results = self.store.query(query_embedding, n_results)
        
        # Format results
        formatted = []
        if results['documents'] and results['documents'][0]:
            for i, doc in enumerate(results['documents'][0]):
                formatted.append({
                    'text': doc,
                    'source': results['metadatas'][0][i].get('source', 'unknown'),
                    'distance': results['distances'][0][i] if results.get('distances') else None
                })
        
        return formatted
    
    def stats(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.store.get_stats()

def main():
    """CLI entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='PKB - Personal Knowledge Base')
    parser.add_argument('command', choices=['init', 'index', 'query', 'stats'])
    parser.add_argument('path', nargs='?', help='File or directory path')
    parser.add_argument('--pattern', default='*.md', help='File pattern for directory indexing')
    parser.add_argument('--results', '-n', type=int, default=5, help='Number of results')
    
    args = parser.parse_args()
    
    pkb = PKB()
    
    if args.command == 'init':
        print("PKB initialized!")
        print(f"Config: {pkb.config.config_path}")
        print(f"Stats: {pkb.stats()}")
    
    elif args.command == 'index':
        if not args.path:
            # Index default paths
            for watch_path in pkb.config.get('watch_paths', []):
                pkb.index_directory(watch_path)
        elif Path(args.path).is_dir():
            pkb.index_directory(args.path, args.pattern)
        else:
            pkb.index_file(args.path)
    
    elif args.command == 'query':
        if not args.path:
            print("Usage: pkb query 'your question'")
            return
        
        results = pkb.query(args.path, args.results)
        
        print(f"\n🔍 Query: {args.path}")
        print(f"Found {len(results)} results:\n")
        
        for i, result in enumerate(results, 1):
            print(f"--- Result {i} ---")
            print(f"Source: {result['source']}")
            if result.get('distance') is not None:
                print(f"Relevance: {1 - result['distance']:.2%}")
            print(f"Content: {result['text'][:300]}...")
            print()
    
    elif args.command == 'stats':
        stats = pkb.stats()
        print(f"📊 PKB Statistics")
        print(f"Total documents: {stats['total_documents']}")
        print(f"Collection: {stats['collection_name']}")

if __name__ == '__main__':
    main()
