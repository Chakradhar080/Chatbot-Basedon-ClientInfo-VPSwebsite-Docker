# VPS Management System - Docker Setup

This is a containerized VPS management system with Ollama integration, SQLite, and MongoDB.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Installation and Setup](#installation-and-setup)
3. [Project Structure](#project-structure)
4. [Application Workflow](#application-workflow)
5. [Chatbot Features](#chatbot-features)
6. [Features Overview](#features-overview)
7. [Usage](#usage)
8. [Configuration](#configuration)
9. [Troubleshooting](#troubleshooting)
10. [Development](#development)

## Prerequisites

1. **Docker Desktop** must be installed and running (Windows/Mac) or Docker Engine (Linux)
2. **Ollama** must be installed and running on your host machine
3. An Ollama model (like `llama3`) must be pulled

## Installation and Setup

### 1. Install Prerequisites

#### Install Docker
- **Windows/Mac**: Download and install [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- **Linux**: Install Docker Engine following [official instructions](https://docs.docker.com/engine/install/)

#### Install Ollama
- **Windows**: Download from [https://ollama.com/download](https://ollama.com/download) (Windows Preview)
- **Mac**: `brew install ollama` or download from [https://ollama.com/download](https://ollama.com/download)
- **Linux**: 
  ```bash
  curl -fsSL https://ollama.ai/install.sh | sh
  ```

### 2. Install and Configure Ollama

#### Start Ollama
```bash
ollama serve
```
> **Note**: Keep this terminal session open while using the application

#### Pull Required Models
```bash
ollama pull llama3
```
> **Optional**: You can also use other models like `mistral`, `phi3`, or any other available Ollama model

### 3. Clone and Set Up the Application

If you haven't already, clone or copy the project to your local machine and navigate to the project directory:
```bash
cd /path/to/your/VPS-Docker/VPS
```

### 4. Build and Run the Application

#### Build and Start All Services
```bash
docker-compose up --build -d
```
> **Note**: The `-d` flag runs containers in detached mode (background)

#### Alternative: Run in Foreground (to see logs)
```bash
docker-compose up --build
```

### 5. Verify the Application is Running

Check if all containers are running:
```bash
docker-compose ps
```

You should see all services running:
- `vps_backend` (port 8000)
- `vps_frontend` (port 3000)
- `vps_mcp` (port 8001)
- `vps_mongo` (port 27017)

## Project Structure

```
VPS_Docker/
├── app/
│   ├── __init__.py
│   ├── auth.py           # Authentication module (JWT, OAuth2)
│   ├── chat_service.py   # AI chatbot service integration
│   ├── crud.py          # Database operations (Create, Read, Update, Delete)
│   ├── database.py      # SQLite database operations
│   ├── database_mongo.py # MongoDB operations
│   ├── main.py          # Main FastAPI application
│   ├── models.py        # Database models (VPS plans, clients, invoices, users)
│   └── schemas.py       # Pydantic schemas for data validation
├── mcp_server/
│   ├── requirements.txt # Dependencies for MCP server
│   └── server.py       # MCP server for database operations and LLM integration
├── frontend/
│   ├── dashboard.html  # Main dashboard page
│   ├── dashboard.js    # Dashboard functionality
│   ├── index.html      # Landing page with login/signup
│   ├── payment.html    # Payment page
│   ├── payment.js      # Payment processing
│   ├── script.js       # Main frontend script (login, registration)
│   ├── chatbot.js      # Chatbot interface
│   └── styles.css      # Styling
├── scripts/
├── docker-compose.yml  # Docker Compose configuration
├── Dockerfile          # Backend Docker configuration
├── start_servers.py    # Script to start backend and MCP server
├── requirements.txt    # Python dependencies
└── README.md
```

## Application Workflow

### User Registration and Authentication
1. User visits the landing page (index.html)
2. User can register via signup modal or login via login modal
3. Authentication is handled via JWT tokens stored in sessionStorage and localStorage
4. After successful login, user is redirected to the dashboard

### Dashboard Workflow
1. User lands on dashboard.html after logging in
2. The dashboard.js file validates the JWT token against the backend
3. User profile information is loaded from the `/me` endpoint
4. VPS instances are loaded from the backend
5. User can create, manage (start/stop/restart), and delete VPS instances
6. User can buy VPS plans and access billing information

### VPS Instance Creation Process
1. User clicks "Create Instance" on dashboard
2. Modal appears with instance configuration options
3. User fills in instance details (name, region, plan, OS)
4. User is redirected to payment page with instance data stored in localStorage
5. User completes payment
6. Instance is created in the backend and appears in dashboard

### Data Flow Architecture
- **Backend (FastAPI)**: Handles authentication, user management, CRUD operations for clients, invoices, and VPS instances
- **MCP Server**: Handles database operations (SQLite and MongoDB) and LLM integration
- **Frontend**: Provides user interface and communicates with backend via REST API
- **MongoDB**: Stores chat transcripts and additional data
- **SQLite**: Stores users, clients, invoices, VPS plans, technical specs, FAQs, troubleshooting guides

## Chatbot Features

### AI-Powered VPS Support Assistant
The application includes an AI-powered chatbot that provides VPS management support through Ollama integration.

#### How the Chatbot Works:
1. **Access**: Available via the floating "Ask Bot" button on any page
2. **Database Integration**: First checks SQLite database for FAQs, client info, invoice details, VPS plans
3. **AI Processing**: Uses Ollama to generate intelligent responses to VPS-related questions
4. **Intelligent Routing**: Checks for VPS-related keywords to ensure only relevant questions are processed
5. **Response Format**: Provides concise, professional answers focused on VPS services

#### Chatbot Capabilities:
- Answering common VPS hosting questions
- Providing technical specifications
- Helping with account management
- Answering billing inquiries
- Searching through FAQ database for relevant information
- Handling VPS plan comparisons

#### Technical Implementation:
- Runs on port 8001 (MCP server)
- Uses configurable Ollama models (default: llama3)
- Integrates with both SQLite and MongoDB databases
- Implements topic detection to prevent off-topic queries

## Features Overview

- **Authentication System**: Secure JWT-based authentication with login, signup, and logout functionality
- **User Dashboard**: Comprehensive VPS management interface with instance controls
- **VPS Instance Management**: Create, start, stop, restart, and delete virtual private servers
- **Payment Processing**: Secure payment flow with multiple payment methods
- **Plan Management**: Subscription plans with different tiers (Basic, Professional, Enterprise)
- **Billing Management**: Invoice tracking and payment method management
- **AI Chatbot**: Intelligent support assistant powered by Ollama
- **Automatic dummy data insertion**: VPS plans, clients, invoices, FAQs, and troubleshooting guides are created on startup
- **Database support**: Both SQLite and MongoDB for different use cases
- **Responsive UI**: Bootstrap-based interface that works on all device sizes

## Usage

### Accessing the Application

1. **Web Interface**: Visit [http://localhost:3000](http://localhost:3000) to access the VPS management dashboard
2. **API Documentation**: Visit [http://localhost:8000/docs](http://localhost:8000/docs) for the interactive API documentation
3. **API Endpoint**: Make API calls to [http://localhost:8000](http://localhost:8000) for backend services

### Default Credentials
- **Admin User**: Username: `admin`, Password: `secret` (for backend API)
- **Sample Clients**: Created automatically with dummy data

### Example API Test
```bash
# Test backend health
curl http://localhost:8000/health

# Test MCP server health  
curl http://localhost:8001/health
```

## Configuration

### Environment Variables
The application uses these environment variables:
- `OLLAMA_HOST`: Set to `host.docker.internal:11434` for Windows/Docker Desktop
- `MONGODB_URL`: MongoDB connection string (`mongodb://mongo:27017/vps_mcp_db`)
- `MCP_SERVER_URL`: URL for the MCP server (`http://mcp_server:8001` internally)

### Ollama Model Configuration
To use a different Ollama model:
1. Pull the model: `ollama pull <model-name>`
2. Set environment variable: `export OLLAMA_MODEL=<model-name>`
3. Restart the application

## Troubleshooting

### Common Issues

#### Ollama Connection Issues
- **Symptom**: MCP server logs show Ollama connection errors
- **Solution**: Ensure Ollama is running with `ollama serve` and the correct model is pulled

#### Docker Connection Issues
- **Symptom**: Cannot access services on specified ports
- **Solution**: 
  - Check if Docker Desktop is running
  - Run `docker-compose ps` to verify all services are running
  - Check container logs: `docker-compose logs <service-name>`

#### Frontend Not Loading
- **Symptom**: Blank page or resources not loading on port 3000
- **Solution**: Verify all containers are running and the frontend service is healthy

### Useful Commands

#### View Container Logs
```bash
# View all service logs
docker-compose logs

# View specific service logs
docker-compose logs backend
docker-compose logs mcp_server
docker-compose logs frontend
```

#### Stop the Application
```bash
docker-compose down
```

#### Stop and Remove Containers, Networks, and Volumes
```bash
docker-compose down -v
```

#### Rebuild and Restart
```bash
docker-compose down
docker-compose up --build -d
```

#### Access Container Shell
```bash
# Access backend container
docker-compose exec backend sh

# Access frontend container
docker-compose exec frontend sh

# Access MongoDB container
docker-compose exec mongo bash
```

## Docker Images and Volumes

### Images Created
- `vps-backend`: Main application backend service
- `vps-mcp_server`: MCP server for database and LLM operations
- `nginx:alpine`: Frontend web server
- `mongo:6.0`: MongoDB database

### Volumes
- `mongo_data`: Persistent storage for MongoDB data

## Development

### Running Without Docker Compose (Alternative)
```bash
# Start MongoDB separately
docker run --name vps-mongo -p 27017:27017 -d mongo:6.0

# Build and run the app
docker build -t vps-app .
docker run -p 8000:8000 -p 8001:8001 --network=host -e OLLAMA_HOST=host.docker.internal:11434 vps-app
```

### Development Mode
If you're developing and want to mount local files:
1. Modify `docker-compose.yml` to add volume mounts for hot reloading
2. Use `docker-compose up` without `-d` to see logs in real-time

## Reference Links

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Ollama Documentation](https://github.com/ollama/ollama)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [MongoDB Documentation](https://docs.mongodb.com/)
- [Nginx Documentation](https://nginx.org/en/docs/)

## Stopping the Application

When you're done using the application:
1. Stop the services: `docker-compose down`
2. If you started Ollama separately, stop it with Ctrl+C in the terminal where it's running