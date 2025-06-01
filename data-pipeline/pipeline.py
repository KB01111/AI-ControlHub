"""
Data Pipeline Service for AI-Control Hub

This module handles document ingestion, processing with Unstructured.io,
and storage in HelixDB with vector embeddings.
"""

import os
import json
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
import uuid
import hashlib
from pathlib import Path

class DocumentProcessor:
    """Handles document processing using Unstructured.io"""
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.docx', '.txt', '.html', '.md', '.csv']
        
    async def process_document(self, file_path: str, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Process a document and extract structured content
        
        Args:
            file_path: Path to the document file
            metadata: Additional metadata about the document
            
        Returns:
            Processed document data with chunks and metadata
        """
        try:
            # Simulate Unstructured.io processing
            # In a real implementation, this would call the Unstructured.io API
            
            file_extension = Path(file_path).suffix.lower()
            if file_extension not in self.supported_formats:
                raise ValueError(f"Unsupported file format: {file_extension}")
            
            # Read file content
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Generate document hash for deduplication
            doc_hash = hashlib.sha256(content.encode()).hexdigest()
            
            # Simulate semantic chunking
            chunks = self._create_semantic_chunks(content)
            
            # Extract metadata
            extracted_metadata = self._extract_metadata(file_path, content, metadata)
            
            processed_doc = {
                'id': str(uuid.uuid4()),
                'hash': doc_hash,
                'file_path': file_path,
                'file_type': file_extension,
                'content': content,
                'chunks': chunks,
                'metadata': extracted_metadata,
                'processed_at': datetime.utcnow().isoformat(),
                'chunk_count': len(chunks),
                'character_count': len(content)
            }
            
            return processed_doc
            
        except Exception as e:
            raise Exception(f"Error processing document {file_path}: {str(e)}")
    
    def _create_semantic_chunks(self, content: str, chunk_size: int = 1000, overlap: int = 200) -> List[Dict[str, Any]]:
        """Create semantic chunks from document content"""
        chunks = []
        
        # Simple chunking strategy - in production, use more sophisticated semantic chunking
        words = content.split()
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk_words = words[i:i + chunk_size]
            chunk_text = ' '.join(chunk_words)
            
            chunk = {
                'id': str(uuid.uuid4()),
                'text': chunk_text,
                'start_index': i,
                'end_index': min(i + chunk_size, len(words)),
                'word_count': len(chunk_words),
                'character_count': len(chunk_text)
            }
            chunks.append(chunk)
        
        return chunks
    
    def _extract_metadata(self, file_path: str, content: str, additional_metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Extract metadata from document"""
        file_stats = os.stat(file_path)
        
        metadata = {
            'file_name': os.path.basename(file_path),
            'file_size': file_stats.st_size,
            'created_at': datetime.fromtimestamp(file_stats.st_ctime).isoformat(),
            'modified_at': datetime.fromtimestamp(file_stats.st_mtime).isoformat(),
            'word_count': len(content.split()),
            'character_count': len(content),
            'language': 'en',  # In production, use language detection
            'encoding': 'utf-8'
        }
        
        if additional_metadata:
            metadata.update(additional_metadata)
        
        return metadata

class VectorEmbeddingService:
    """Handles vector embedding generation for documents and chunks"""
    
    def __init__(self):
        # In production, initialize actual embedding model
        self.embedding_model = "mock-embedding-model"
        self.embedding_dimension = 768
    
    async def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate vector embeddings for a list of texts
        
        Args:
            texts: List of text strings to embed
            
        Returns:
            List of embedding vectors
        """
        # Mock embedding generation - in production, use actual embedding model
        embeddings = []
        
        for text in texts:
            # Generate mock embedding based on text hash
            text_hash = hashlib.sha256(text.encode()).hexdigest()
            embedding = [float(int(text_hash[i:i+2], 16)) / 255.0 for i in range(0, min(len(text_hash), self.embedding_dimension * 2), 2)]
            
            # Pad or truncate to correct dimension
            if len(embedding) < self.embedding_dimension:
                embedding.extend([0.0] * (self.embedding_dimension - len(embedding)))
            else:
                embedding = embedding[:self.embedding_dimension]
            
            embeddings.append(embedding)
        
        return embeddings

class HelixDBClient:
    """Client for interacting with HelixDB"""
    
    def __init__(self, connection_url: str):
        self.connection_url = connection_url
        self.connected = False
    
    async def connect(self):
        """Connect to HelixDB"""
        # In production, establish actual HelixDB connection
        self.connected = True
        print(f"Connected to HelixDB at {self.connection_url}")
    
    async def store_document(self, document: Dict[str, Any], embeddings: List[List[float]]) -> str:
        """
        Store document and its embeddings in HelixDB
        
        Args:
            document: Processed document data
            embeddings: Vector embeddings for document chunks
            
        Returns:
            Document ID in HelixDB
        """
        if not self.connected:
            await self.connect()
        
        # Mock storage - in production, use actual HelixDB API
        doc_id = document['id']
        
        # Store document metadata
        print(f"Storing document {doc_id} with {len(document['chunks'])} chunks")
        
        # Store chunks with embeddings
        for i, (chunk, embedding) in enumerate(zip(document['chunks'], embeddings)):
            chunk_id = chunk['id']
            print(f"Storing chunk {chunk_id} with embedding dimension {len(embedding)}")
        
        # Emit event for downstream processing
        await self._emit_insert_event(doc_id, document)
        
        return doc_id
    
    async def _emit_insert_event(self, doc_id: str, document: Dict[str, Any]):
        """Emit insert event for downstream processing"""
        event = {
            'event_type': 'document_inserted',
            'document_id': doc_id,
            'tenant_id': document.get('metadata', {}).get('tenant_id'),
            'timestamp': datetime.utcnow().isoformat(),
            'metadata': {
                'chunk_count': document['chunk_count'],
                'file_type': document['file_type'],
                'character_count': document['character_count']
            }
        }
        
        # In production, publish to NATS or other message broker
        print(f"Emitted insert event: {json.dumps(event, indent=2)}")

class DataPipeline:
    """Main data pipeline orchestrator"""
    
    def __init__(self, helixdb_url: str):
        self.document_processor = DocumentProcessor()
        self.embedding_service = VectorEmbeddingService()
        self.helixdb_client = HelixDBClient(helixdb_url)
        
    async def process_file(self, file_path: str, tenant_id: str, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Process a single file through the complete pipeline
        
        Args:
            file_path: Path to the file to process
            tenant_id: Tenant ID for multi-tenant isolation
            metadata: Additional metadata
            
        Returns:
            Processing result with document ID and statistics
        """
        try:
            # Add tenant ID to metadata
            if metadata is None:
                metadata = {}
            metadata['tenant_id'] = tenant_id
            
            # Step 1: Process document
            print(f"Processing document: {file_path}")
            document = await self.document_processor.process_document(file_path, metadata)
            
            # Step 2: Generate embeddings
            print(f"Generating embeddings for {len(document['chunks'])} chunks")
            chunk_texts = [chunk['text'] for chunk in document['chunks']]
            embeddings = await self.embedding_service.generate_embeddings(chunk_texts)
            
            # Step 3: Store in HelixDB
            print(f"Storing document in HelixDB")
            doc_id = await self.helixdb_client.store_document(document, embeddings)
            
            result = {
                'success': True,
                'document_id': doc_id,
                'file_path': file_path,
                'tenant_id': tenant_id,
                'statistics': {
                    'chunk_count': document['chunk_count'],
                    'character_count': document['character_count'],
                    'word_count': document['metadata']['word_count'],
                    'file_size': document['metadata']['file_size']
                },
                'processed_at': document['processed_at']
            }
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'file_path': file_path,
                'tenant_id': tenant_id
            }
    
    async def process_batch(self, file_paths: List[str], tenant_id: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Process multiple files in batch
        
        Args:
            file_paths: List of file paths to process
            tenant_id: Tenant ID for multi-tenant isolation
            metadata: Additional metadata
            
        Returns:
            List of processing results
        """
        tasks = []
        for file_path in file_paths:
            task = self.process_file(file_path, tenant_id, metadata)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle exceptions
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append({
                    'success': False,
                    'error': str(result),
                    'file_path': file_paths[i],
                    'tenant_id': tenant_id
                })
            else:
                processed_results.append(result)
        
        return processed_results

# Example usage and testing
async def main():
    """Example usage of the data pipeline"""
    
    # Initialize pipeline
    pipeline = DataPipeline("postgresql://helix:helix@localhost:5433/helixdb")
    
    # Create a test document
    test_file = "/tmp/test_document.txt"
    with open(test_file, 'w') as f:
        f.write("""
        This is a test document for the AI-Control Hub data pipeline.
        
        The document contains multiple paragraphs that will be processed
        and chunked for vector storage in HelixDB.
        
        This system supports multi-tenant architecture with secure
        data isolation and comprehensive observability.
        """)
    
    # Process the document
    result = await pipeline.process_file(
        test_file, 
        tenant_id="test-tenant-123",
        metadata={
            'source': 'test',
            'category': 'documentation',
            'author': 'AI-Control Hub'
        }
    )
    
    print("Processing result:")
    print(json.dumps(result, indent=2))
    
    # Clean up
    os.remove(test_file)

if __name__ == "__main__":
    asyncio.run(main())

