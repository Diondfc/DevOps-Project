# Architecture Diagram

## System Architecture Overview

```mermaid
graph TB
    subgraph "Client Layer"
        WEB[Web Browser]
        API_CLIENT[API Client]
        MOBILE[Mobile App]
    end

    subgraph "AWS Cloud"
        subgraph "VPC (10.0.0.0/16)"
            subgraph "Public Subnet"
                EC2[EC2 Instance<br/>Flask API]
                ALB[Application Load Balancer]
            end
            
            subgraph "Private Subnet"
                NEPTUNE[Amazon Neptune<br/>Graph Database]
            end
            
            subgraph "Security Groups"
                SG1[EC2 Security Group]
                SG2[Neptune Security Group]
            end
        end
        
        subgraph "Storage & AI"
            S3[S3 Bucket<br/>Data Ingestion]
            BEDROCK[Amazon Bedrock<br/>AI Summarization]
        end
        
        subgraph "Monitoring"
            CW[CloudWatch]
            CT[CloudTrail]
        end
        
        subgraph "DNS (Optional)"
            R53[Route53]
        end
    end

    subgraph "Local Development"
        DOCKER[Docker Compose]
        NEPTUNE_LOCAL[Neptune Local]
        MINIO[MinIO S3]
        MOCK[Mock Bedrock]
    end

    %% Client connections
    WEB --> ALB
    API_CLIENT --> ALB
    MOBILE --> ALB

    %% Load balancer to EC2
    ALB --> EC2

    %% EC2 to services
    EC2 --> NEPTUNE
    EC2 --> S3
    EC2 --> BEDROCK

    %% Security groups
    SG1 --> EC2
    SG2 --> NEPTUNE

    %% Monitoring
    EC2 --> CW
    NEPTUNE --> CW
    S3 --> CW

    %% DNS
    R53 --> ALB

    %% Local development
    DOCKER --> NEPTUNE_LOCAL
    DOCKER --> MINIO
    DOCKER --> MOCK

    %% Styling
    classDef aws fill:#ff9900,stroke:#232f3e,stroke-width:2px,color:#fff
    classDef client fill:#4CAF50,stroke:#2E7D32,stroke-width:2px,color:#fff
    classDef local fill:#2196F3,stroke:#1565C0,stroke-width:2px,color:#fff

    class EC2,NEPTUNE,S3,BEDROCK,CW,CT,R53,ALB,SG1,SG2 aws
    class WEB,API_CLIENT,MOBILE client
    class DOCKER,NEPTUNE_LOCAL,MINIO,MOCK local
```

## Data Flow Diagram

```mermaid
sequenceDiagram
    participant Client
    participant API as Flask API
    participant S3 as S3 Bucket
    participant Neptune as Neptune DB
    participant Bedrock as Bedrock AI

    Note over Client,Bedrock: Request Flow (1-7)

    Client->>API: 1. API Request
    API->>API: 2. Authentication & Validation
    
    alt Data Ingestion Request
        API->>S3: 3. Download RDF File
        S3-->>API: RDF Content
        API->>Neptune: 4. Load Graph Data
        Neptune-->>API: Load Confirmation
    else Query Request
        API->>Neptune: 4. Execute Gremlin Query
        Neptune-->>API: Graph Results
    else Summarization Request
        API->>Bedrock: 4. AI Processing
        Bedrock-->>API: Summary Text
    end
    
    API->>API: 5. Process Results
    API->>API: 6. Format Response
    API-->>Client: 7. JSON Response
```

## Network Architecture

```mermaid
graph TB
    subgraph "Internet"
        INTERNET[Internet Gateway]
    end

    subgraph "VPC (10.0.0.0/16)"
        subgraph "Public Subnet (10.0.1.0/24)"
            EC2[EC2 Instance<br/>10.0.1.10]
            NAT[NAT Gateway<br/>10.0.1.1]
        end
        
        subgraph "Private Subnet (10.0.2.0/24)"
            NEPTUNE[Neptune Cluster<br/>10.0.2.10]
        end
        
        subgraph "Route Tables"
            RT_PUBLIC[Public Route Table]
            RT_PRIVATE[Private Route Table]
        end
    end

    subgraph "AWS Services"
        S3[S3 Bucket]
        BEDROCK[Bedrock]
        CW[CloudWatch]
    end

    %% Internet connections
    INTERNET --> EC2
    INTERNET --> NAT

    %% VPC internal routing
    EC2 --> RT_PUBLIC
    NEPTUNE --> RT_PRIVATE
    RT_PUBLIC --> INTERNET
    RT_PRIVATE --> NAT

    %% Service connections
    EC2 --> S3
    EC2 --> BEDROCK
    EC2 --> NEPTUNE
    EC2 --> CW

    %% Styling
    classDef vpc fill:#ff9900,stroke:#232f3e,stroke-width:2px,color:#fff
    classDef internet fill:#4CAF50,stroke:#2E7D32,stroke-width:2px,color:#fff
    classDef aws fill:#2196F3,stroke:#1565C0,stroke-width:2px,color:#fff

    class EC2,NEPTUNE,RT_PUBLIC,RT_PRIVATE,NAT vpc
    class INTERNET internet
    class S3,BEDROCK,CW aws
```

## Deployment Pipeline

```mermaid
graph LR
    subgraph "Development"
        DEV[Local Development<br/>Docker Compose]
        TEST[Unit Tests]
        LINT[Code Linting]
    end

    subgraph "CI/CD Pipeline"
        GITHUB[GitHub Actions]
        BUILD[Docker Build]
        SECURITY[Security Scan]
        DEPLOY[Deploy to AWS]
    end

    subgraph "Infrastructure"
        TERRAFORM[Terraform Apply]
        ECR[ECR Push]
        ECS[ECS Deploy]
    end

    subgraph "Production"
        PROD[Production Environment]
        MONITOR[Monitoring]
        ALERT[Alerting]
    end

    %% Flow
    DEV --> TEST
    TEST --> LINT
    LINT --> GITHUB
    GITHUB --> BUILD
    BUILD --> SECURITY
    SECURITY --> DEPLOY
    DEPLOY --> TERRAFORM
    TERRAFORM --> ECR
    ECR --> ECS
    ECS --> PROD
    PROD --> MONITOR
    MONITOR --> ALERT

    %% Styling
    classDef dev fill:#4CAF50,stroke:#2E7D32,stroke-width:2px,color:#fff
    classDef cicd fill:#FF9800,stroke:#F57C00,stroke-width:2px,color:#fff
    classDef infra fill:#2196F3,stroke:#1565C0,stroke-width:2px,color:#fff
    classDef prod fill:#9C27B0,stroke:#6A1B9A,stroke-width:2px,color:#fff

    class DEV,TEST,LINT dev
    class GITHUB,BUILD,SECURITY,DEPLOY cicd
    class TERRAFORM,ECR,ECS infra
    class PROD,MONITOR,ALERT prod
```

## Component Relationships

```mermaid
erDiagram
    API ||--o{ ENTITY : manages
    API ||--o{ QUERY : executes
    API ||--o{ SUMMARY : generates
    
    ENTITY ||--o{ PROPERTY : has
    ENTITY ||--o{ RELATIONSHIP : participates
    
    NEPTUNE ||--o{ ENTITY : stores
    NEPTUNE ||--o{ RELATIONSHIP : stores
    
    S3 ||--o{ FILE : stores
    FILE ||--o{ ENTITY : contains
    
    BEDROCK ||--o{ SUMMARY : generates
    
    API {
        string id
        string name
        string version
        string status
    }
    
    ENTITY {
        string id
        string label
        string type
        json properties
    }
    
    QUERY {
        string id
        string gremlin_query
        json results
        timestamp created_at
    }
    
    SUMMARY {
        string id
        string original_text
        string summary
        int max_length
        timestamp created_at
    }
    
    PROPERTY {
        string name
        string value
        string type
    }
    
    RELATIONSHIP {
        string id
        string label
        string source_id
        string target_id
    }
    
    FILE {
        string key
        string bucket
        string content_type
        int size
        timestamp uploaded_at
    }
```
