"""
Unit tests for DDI API
"""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from app import app, build_ddi_sparql_query, format_ddi_evidence, SPARQLClient, BedrockClient

@pytest.fixture
def client():
    """Create test client"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

@pytest.fixture
def mock_sparql_results():
    """Mock SPARQL query results"""
    return [
        {
            'interaction': 'http://example.org/interaction/1',
            'severity': 'Moderate',
            'mechanism': 'Pharmacokinetic',
            'evidence': 'Increased plasma concentration',
            'source': 'Clinical study',
            'confidence': '0.85'
        },
        {
            'interaction': 'http://example.org/interaction/2',
            'severity': 'Severe',
            'mechanism': 'Pharmacodynamic',
            'evidence': 'Enhanced therapeutic effect',
            'source': 'Case report',
            'confidence': '0.92'
        }
    ]

@pytest.fixture
def mock_bedrock_response():
    """Mock Bedrock response"""
    return {
        'summary': 'Mock summary of drug interactions',
        'original_text': 'Mock evidence text',
        'max_length': 200
    }

class TestHealthEndpoint:
    """Test health check endpoint"""
    
    @patch('app.sparql_client.query')
    @patch('app.requests.get')
    def test_health_check_success(self, mock_get, mock_query):
        """Test successful health check"""
        mock_query.return_value = [{'s': 'test'}]
        mock_get.return_value.status_code = 200
        
        response = client.get('/health')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'ok'
        assert 'timestamp' in data
        assert 'services' in data
        assert data['services']['neptune'] == 'ok'
        assert data['services']['bedrock'] == 'ok'
    
    @patch('app.sparql_client.query')
    @patch('app.requests.get')
    def test_health_check_neptune_error(self, mock_get, mock_query):
        """Test health check with Neptune error"""
        mock_query.side_effect = Exception("Neptune error")
        mock_get.return_value.status_code = 200
        
        response = client.get('/health')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'ok'
        assert data['services']['neptune'] == 'error'
        assert data['services']['bedrock'] == 'ok'

class TestDDIEndpoints:
    """Test DDI analysis endpoints"""
    
    @patch('app.bedrock_client.summarize')
    @patch('app.sparql_client.query')
    def test_ddi_post_success(self, mock_query, mock_summarize, client, mock_sparql_results, mock_bedrock_response):
        """Test successful DDI POST request"""
        mock_query.return_value = mock_sparql_results
        mock_summarize.return_value = mock_bedrock_response['summary']
        
        response = client.post('/ddi', json={
            'drugA': 'Aspirin',
            'drugB': 'Warfarin'
        })
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['drugA'] == 'Aspirin'
        assert data['drugB'] == 'Warfarin'
        assert len(data['evidence']) == 2
        assert 'summary' in data
        assert 'timestamp' in data
    
    @patch('app.bedrock_client.summarize')
    @patch('app.sparql_client.query')
    def test_ddi_get_success(self, mock_query, mock_summarize, client, mock_sparql_results, mock_bedrock_response):
        """Test successful DDI GET request"""
        mock_query.return_value = mock_sparql_results
        mock_summarize.return_value = mock_bedrock_response['summary']
        
        response = client.get('/ddi?q=Aspirin,Warfarin')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['drugA'] == 'Aspirin'
        assert data['drugB'] == 'Warfarin'
        assert len(data['evidence']) == 2
        assert 'summary' in data
    
    def test_ddi_post_missing_data(self, client):
        """Test DDI POST with missing data"""
        response = client.post('/ddi')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_ddi_post_missing_drugs(self, client):
        """Test DDI POST with missing drug names"""
        response = client.post('/ddi', json={
            'drugA': 'Aspirin'
        })
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_ddi_post_same_drugs(self, client):
        """Test DDI POST with same drug for both"""
        response = client.post('/ddi', json={
            'drugA': 'Aspirin',
            'drugB': 'Aspirin'
        })
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_ddi_get_missing_query(self, client):
        """Test DDI GET with missing query parameter"""
        response = client.get('/ddi')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_ddi_get_invalid_query(self, client):
        """Test DDI GET with invalid query format"""
        response = client.get('/ddi?q=Aspirin')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    @patch('app.bedrock_client.summarize')
    @patch('app.sparql_client.query')
    def test_ddi_no_evidence(self, mock_query, mock_summarize, client):
        """Test DDI analysis with no evidence found"""
        mock_query.return_value = []
        
        response = client.post('/ddi', json={
            'drugA': 'DrugA',
            'drugB': 'DrugB'
        })
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['evidence'] == []
        assert 'No known interactions found' in data['summary']
    
    @patch('app.sparql_client.query')
    def test_ddi_sparql_error(self, mock_query, client):
        """Test DDI analysis with SPARQL error"""
        mock_query.side_effect = Exception("SPARQL error")
        
        response = client.post('/ddi', json={
            'drugA': 'Aspirin',
            'drugB': 'Warfarin'
        })
        
        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'error' in data
    
    @patch('app.bedrock_client.summarize')
    @patch('app.sparql_client.query')
    def test_ddi_bedrock_error(self, mock_query, mock_summarize, client, mock_sparql_results):
        """Test DDI analysis with Bedrock error"""
        mock_query.return_value = mock_sparql_results
        mock_summarize.side_effect = Exception("Bedrock error")
        
        response = client.post('/ddi', json={
            'drugA': 'Aspirin',
            'drugB': 'Warfarin'
        })
        
        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'error' in data

class TestUtilityFunctions:
    """Test utility functions"""
    
    def test_build_ddi_sparql_query(self):
        """Test SPARQL query building"""
        query = build_ddi_sparql_query('Aspirin', 'Warfarin')
        
        assert 'Aspirin' in query
        assert 'Warfarin' in query
        assert 'SELECT' in query
        assert 'WHERE' in query
        assert 'DrugDrugInteraction' in query
    
    def test_format_ddi_evidence(self, mock_sparql_results):
        """Test evidence formatting"""
        evidence = format_ddi_evidence(mock_sparql_results)
        
        assert len(evidence) == 2
        assert 'Moderate' in evidence[0]
        assert 'Pharmacokinetic' in evidence[0]
        assert 'Severe' in evidence[1]
        assert 'Pharmacodynamic' in evidence[1]

class TestSPARQLClient:
    """Test SPARQL client"""
    
    @patch('app.SPARQLWrapper')
    def test_sparql_query_success(self, mock_sparql_wrapper):
        """Test successful SPARQL query"""
        mock_wrapper = Mock()
        mock_wrapper.query.return_value.convert.return_value = {
            'results': {
                'bindings': [
                    {'s': {'value': 'http://example.org/subject'}}
                ]
            }
        }
        mock_sparql_wrapper.return_value = mock_wrapper
        
        client = SPARQLClient('http://localhost:8182')
        results = client.query('SELECT ?s WHERE { ?s ?p ?o }')
        
        assert len(results) == 1
        assert results[0]['s'] == 'http://example.org/subject'
    
    @patch('app.SPARQLWrapper')
    def test_sparql_query_error(self, mock_sparql_wrapper):
        """Test SPARQL query error"""
        mock_wrapper = Mock()
        mock_wrapper.query.side_effect = Exception("SPARQL error")
        mock_sparql_wrapper.return_value = mock_wrapper
        
        client = SPARQLClient('http://localhost:8182')
        
        with pytest.raises(Exception):
            client.query('SELECT ?s WHERE { ?s ?p ?o }')

class TestBedrockClient:
    """Test Bedrock client"""
    
    @patch('app.requests.post')
    def test_summarize_success(self, mock_post):
        """Test successful summarization"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {'summary': 'Test summary'}
        mock_post.return_value = mock_response
        
        client = BedrockClient('http://localhost:8090')
        summary = client.summarize(['Evidence 1', 'Evidence 2'])
        
        assert summary == 'Test summary'
        mock_post.assert_called_once()
    
    @patch('app.requests.post')
    def test_summarize_error(self, mock_post):
        """Test summarization error"""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_post.return_value = mock_response
        
        client = BedrockClient('http://localhost:8090')
        
        with pytest.raises(Exception):
            client.summarize(['Evidence 1', 'Evidence 2'])

class TestDrugsEndpoint:
    """Test drugs listing endpoint"""
    
    @patch('app.sparql_client.query')
    def test_list_drugs_success(self, mock_query, client):
        """Test successful drugs listing"""
        mock_query.return_value = [
            {'drug': 'http://example.org/drug/1', 'label': 'Aspirin'},
            {'drug': 'http://example.org/drug/2', 'label': 'Warfarin'}
        ]
        
        response = client.get('/drugs')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data['drugs']) == 2
        assert data['count'] == 2
        assert data['drugs'][0]['name'] == 'Aspirin'
        assert data['drugs'][1]['name'] == 'Warfarin'
    
    @patch('app.sparql_client.query')
    def test_list_drugs_error(self, mock_query, client):
        """Test drugs listing error"""
        mock_query.side_effect = Exception("SPARQL error")
        
        response = client.get('/drugs')
        
        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'error' in data

if __name__ == '__main__':
    pytest.main([__file__])
