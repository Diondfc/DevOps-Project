#!/usr/bin/env python3
"""
Sample data loader for Knowledge Graph API
Loads RDF/Turtle data into Neptune database
"""

import os
import sys
import logging
from pathlib import Path
from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, FOAF
from gremlin_python.driver import client, serializer
import json

# Add the services directory to the path
sys.path.append(str(Path(__file__).parent.parent.parent / 'services' / 'api'))

from config.settings import get_config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Custom namespaces
EX = Namespace("http://example.org/")

class KnowledgeGraphLoader:
    """Loader for RDF data into Neptune"""
    
    def __init__(self, neptune_endpoint, neptune_port=8182):
        self.neptune_endpoint = neptune_endpoint
        self.neptune_port = neptune_port
        self.client = None
        self.connect()
    
    def connect(self):
        """Connect to Neptune"""
        try:
            self.client = client.Client(
                f'wss://{self.neptune_endpoint}:{self.neptune_port}/gremlin',
                'g',
                message_serializer=serializer.GraphSONSerializersV2d0()
            )
            logger.info("Connected to Neptune successfully")
        except Exception as e:
            logger.error(f"Failed to connect to Neptune: {e}")
            raise
    
    def load_rdf_file(self, file_path):
        """Load RDF file into Neptune"""
        try:
            # Parse RDF file
            g = Graph()
            g.parse(file_path, format='turtle')
            
            logger.info(f"Parsed RDF file: {file_path}")
            logger.info(f"Found {len(g)} triples")
            
            # Load entities into Neptune
            entities_loaded = 0
            relationships_loaded = 0
            
            # Load all subjects as vertices
            subjects = set()
            for s, p, o in g:
                subjects.add(s)
                if isinstance(o, Literal):
                    subjects.add(s)  # Only subjects become vertices for literals
            
            # Create vertices
            for subject in subjects:
                if not isinstance(subject, Literal):
                    entity_id = self._get_entity_id(subject)
                    entity_type = self._get_entity_type(subject, g)
                    
                    # Create vertex
                    self.client.submit(f"g.addV('{entity_type}').property('id', '{entity_id}')")
                    entities_loaded += 1
                    
                    # Add properties
                    for p, o in g.predicate_objects(subject):
                        if isinstance(o, Literal):
                            prop_name = self._get_property_name(p)
                            prop_value = str(o)
                            self.client.submit(
                                f"g.V('{entity_id}').property('{prop_name}', '{prop_value}')"
                            )
            
            # Create edges
            for s, p, o in g:
                if not isinstance(s, Literal) and not isinstance(o, Literal):
                    source_id = self._get_entity_id(s)
                    target_id = self._get_entity_id(o)
                    edge_label = self._get_property_name(p)
                    
                    # Create edge
                    self.client.submit(
                        f"g.V('{source_id}').addE('{edge_label}').to(g.V('{target_id}'))"
                    )
                    relationships_loaded += 1
            
            logger.info(f"Loaded {entities_loaded} entities and {relationships_loaded} relationships")
            return entities_loaded, relationships_loaded
            
        except Exception as e:
            logger.error(f"Failed to load RDF file: {e}")
            raise
    
    def _get_entity_id(self, uri):
        """Extract entity ID from URI"""
        if hasattr(uri, 'fragment') and uri.fragment:
            return uri.fragment
        return str(uri).split('/')[-1]
    
    def _get_entity_type(self, uri, graph):
        """Get entity type from RDF graph"""
        # Check for rdf:type
        for p, o in graph.predicate_objects(uri):
            if p == RDF.type:
                if o == FOAF.Person:
                    return 'Person'
                elif o == FOAF.Organization:
                    return 'Organization'
                elif str(o).startswith('http://example.org/'):
                    return str(o).split('/')[-1]
        
        # Default type
        return 'Entity'
    
    def _get_property_name(self, predicate):
        """Get property name from predicate URI"""
        if predicate == FOAF.name:
            return 'name'
        elif predicate == FOAF.age:
            return 'age'
        elif predicate == FOAF.email:
            return 'email'
        elif predicate == FOAF.homepage:
            return 'homepage'
        elif str(predicate).startswith('http://example.org/'):
            return str(predicate).split('/')[-1]
        else:
            return str(predicate).split('/')[-1]
    
    def get_graph_stats(self):
        """Get graph statistics"""
        try:
            vertex_count = next(self.client.submit("g.V().count()"), 0)
            edge_count = next(self.client.submit("g.E().count()"), 0)
            
            return {
                'vertices': vertex_count,
                'edges': edge_count
            }
        except Exception as e:
            logger.error(f"Failed to get graph stats: {e}")
            return {'vertices': 0, 'edges': 0}
    
    def clear_graph(self):
        """Clear all data from the graph"""
        try:
            self.client.submit("g.V().drop()")
            logger.info("Cleared all data from the graph")
        except Exception as e:
            logger.error(f"Failed to clear graph: {e}")
            raise

def main():
    """Main function"""
    # Get configuration
    config = get_config()
    
    # Initialize loader
    loader = KnowledgeGraphLoader(
        neptune_endpoint=config.NEPTUNE_ENDPOINT,
        neptune_port=config.NEPTUNE_PORT
    )
    
    # Get sample data file path
    sample_file = Path(__file__).parent.parent / 'sample.rdf'
    
    if not sample_file.exists():
        logger.error(f"Sample data file not found: {sample_file}")
        return
    
    try:
        # Clear existing data (optional)
        # loader.clear_graph()
        
        # Load sample data
        entities, relationships = loader.load_rdf_file(sample_file)
        
        # Get final stats
        stats = loader.get_graph_stats()
        
        logger.info("Data loading completed successfully!")
        logger.info(f"Entities loaded: {entities}")
        logger.info(f"Relationships loaded: {relationships}")
        logger.info(f"Total vertices: {stats['vertices']}")
        logger.info(f"Total edges: {stats['edges']}")
        
    except Exception as e:
        logger.error(f"Data loading failed: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
