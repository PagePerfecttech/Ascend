#!/bin/bash

################################################################################
# Railway Backend Deployment Setup Script
# 
# This script automates the setup of Railway backend deployment for the
# AI SEO Agent SaaS Platform.
#
# Usage: bash scripts/railway_setup.sh [options]
# Options:
#   --help              Show this help message
#   --install-cli       Install Railway CLI
#   --login             Login to Railway
#   --create-project    Create new Railway project
#   --configure-env     Configure environment variables
#   --deploy            Deploy to Railway
#   --test              Test deployment
#   --all               Run all steps
#
################################################################################

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="ai-seo-agent-saas"
ENVIRONMENT="production"
REGION="us-west"
DOCKER_IMAGE="ai-seo-agent-saas:latest"

# Functions
print_header() {
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}================================${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

# Check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Install Railway CLI
install_railway_cli() {
    print_header "Installing Railway CLI"
    
    if command_exists railway; then
        print_success "Railway CLI is already installed"
        railway --version
        return 0
    fi
    
    print_info "Installing Railway CLI..."
    
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        curl -L https://railway.app/install.sh | bash
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        brew install railway
    elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
        # Windows
        print_error "Please install Railway CLI manually from https://railway.app"
        return 1
    else
        print_error "Unsupported operating system"
        return 1
    fi
    
    print_success "Railway CLI installed successfully"
}

# Login to Railway
login_railway() {
    print_header "Logging in to Railway"
    
    if ! command_exists railway; then
        print_error "Railway CLI is not installed"
        return 1
    fi
    
    print_info "Opening Railway login page..."
    railway login
    
    print_success "Logged in to Railway successfully"
}

# Create Railway project
create_railway_project() {
    print_header "Creating Railway Project"
    
    if ! command_exists railway; then
        print_error "Railway CLI is not installed"
        return 1
    fi
    
    print_info "Creating project: $PROJECT_NAME"
    railway init --name "$PROJECT_NAME"
    
    print_success "Railway project created successfully"
}

# Configure environment variables
configure_environment_variables() {
    print_header "Configuring Environment Variables"
    
    if ! command_exists railway; then
        print_error "Railway CLI is not installed"
        return 1
    fi
    
    # Check if .env file exists
    if [ ! -f ".env" ]; then
        print_warning ".env file not found"
        print_info "Creating .env from .env.example..."
        
        if [ -f ".env.example" ]; then
            cp .env.example .env
            print_success ".env file created from .env.example"
        else
            print_error ".env.example file not found"
            return 1
        fi
    fi
    
    print_info "Loading environment variables from .env..."
    
    # Load environment variables
    set -a
    source .env
    set +a
    
    # Set Railway environment variables
    print_info "Setting Railway environment variables..."
    
    # Database configuration
    if [ -n "$DATABASE_URL" ]; then
        railway variables set DATABASE_URL "$DATABASE_URL"
        print_success "DATABASE_URL set"
    fi
    
    if [ -n "$DATABASE_POOL_URL" ]; then
        railway variables set DATABASE_POOL_URL "$DATABASE_POOL_URL"
        print_success "DATABASE_POOL_URL set"
    fi
    
    # R2 Storage configuration
    if [ -n "$R2_ACCOUNT_ID" ]; then
        railway variables set R2_ACCOUNT_ID "$R2_ACCOUNT_ID"
        print_success "R2_ACCOUNT_ID set"
    fi
    
    if [ -n "$R2_BUCKET_NAME" ]; then
        railway variables set R2_BUCKET_NAME "$R2_BUCKET_NAME"
        print_success "R2_BUCKET_NAME set"
    fi
    
    if [ -n "$R2_ACCESS_KEY_ID" ]; then
        railway variables set R2_ACCESS_KEY_ID "$R2_ACCESS_KEY_ID"
        print_success "R2_ACCESS_KEY_ID set"
    fi
    
    if [ -n "$R2_SECRET_ACCESS_KEY" ]; then
        railway variables set R2_SECRET_ACCESS_KEY "$R2_SECRET_ACCESS_KEY"
        print_success "R2_SECRET_ACCESS_KEY set"
    fi
    
    if [ -n "$R2_ENDPOINT" ]; then
        railway variables set R2_ENDPOINT "$R2_ENDPOINT"
        print_success "R2_ENDPOINT set"
    fi
    
    # Application configuration
    railway variables set ENVIRONMENT "$ENVIRONMENT"
    railway variables set DEBUG "false"
    railway variables set LOG_LEVEL "INFO"
    
    print_success "Environment variables configured successfully"
}

# Build Docker image
build_docker_image() {
    print_header "Building Docker Image"
    
    if ! command_exists docker; then
        print_error "Docker is not installed"
        return 1
    fi
    
    print_info "Building Docker image: $DOCKER_IMAGE"
    docker build -t "$DOCKER_IMAGE" .
    
    print_success "Docker image built successfully"
}

# Test local deployment
test_local_deployment() {
    print_header "Testing Local Deployment"
    
    if ! command_exists docker; then
        print_error "Docker is not installed"
        return 1
    fi
    
    print_info "Starting Docker container..."
    
    # Load environment variables
    set -a
    source .env
    set +a
    
    # Run container
    docker run -d \
        -p 8000:8000 \
        -e DATABASE_URL="$DATABASE_URL" \
        -e R2_ACCOUNT_ID="$R2_ACCOUNT_ID" \
        -e R2_BUCKET_NAME="$R2_BUCKET_NAME" \
        -e R2_ACCESS_KEY_ID="$R2_ACCESS_KEY_ID" \
        -e R2_SECRET_ACCESS_KEY="$R2_SECRET_ACCESS_KEY" \
        -e R2_ENDPOINT="$R2_ENDPOINT" \
        -e ENVIRONMENT="$ENVIRONMENT" \
        -e DEBUG="false" \
        --name test-container \
        "$DOCKER_IMAGE"
    
    print_info "Waiting for container to start..."
    sleep 5
    
    # Test health endpoint
    print_info "Testing health endpoint..."
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        print_success "Health endpoint is responding"
    else
        print_error "Health endpoint is not responding"
        docker logs test-container
        docker stop test-container
        docker rm test-container
        return 1
    fi
    
    # Stop container
    print_info "Stopping test container..."
    docker stop test-container
    docker rm test-container
    
    print_success "Local deployment test passed"
}

# Deploy to Railway
deploy_to_railway() {
    print_header "Deploying to Railway"
    
    if ! command_exists railway; then
        print_error "Railway CLI is not installed"
        return 1
    fi
    
    print_info "Deploying to Railway..."
    railway up
    
    print_success "Deployment to Railway completed"
}

# Test Railway deployment
test_railway_deployment() {
    print_header "Testing Railway Deployment"
    
    if ! command_exists railway; then
        print_error "Railway CLI is not installed"
        return 1
    fi
    
    print_info "Getting Railway deployment URL..."
    RAILWAY_URL=$(railway domain)
    
    if [ -z "$RAILWAY_URL" ]; then
        print_error "Could not get Railway deployment URL"
        return 1
    fi
    
    print_info "Testing health endpoint: $RAILWAY_URL/health"
    
    if curl -f "$RAILWAY_URL/health" > /dev/null 2>&1; then
        print_success "Railway deployment is responding"
    else
        print_error "Railway deployment is not responding"
        return 1
    fi
    
    print_success "Railway deployment test passed"
}

# Show help
show_help() {
    cat << EOF
Railway Backend Deployment Setup Script

Usage: bash scripts/railway_setup.sh [options]

Options:
    --help              Show this help message
    --install-cli       Install Railway CLI
    --login             Login to Railway
    --create-project    Create new Railway project
    --configure-env     Configure environment variables
    --build-docker      Build Docker image
    --test-local        Test local deployment
    --deploy            Deploy to Railway
    --test-railway      Test Railway deployment
    --all               Run all steps

Examples:
    # Install Railway CLI
    bash scripts/railway_setup.sh --install-cli
    
    # Run all setup steps
    bash scripts/railway_setup.sh --all
    
    # Deploy to Railway
    bash scripts/railway_setup.sh --deploy

EOF
}

# Main script
main() {
    if [ $# -eq 0 ]; then
        show_help
        return 0
    fi
    
    case "$1" in
        --help)
            show_help
            ;;
        --install-cli)
            install_railway_cli
            ;;
        --login)
            login_railway
            ;;
        --create-project)
            create_railway_project
            ;;
        --configure-env)
            configure_environment_variables
            ;;
        --build-docker)
            build_docker_image
            ;;
        --test-local)
            test_local_deployment
            ;;
        --deploy)
            deploy_to_railway
            ;;
        --test-railway)
            test_railway_deployment
            ;;
        --all)
            print_header "Running Complete Railway Setup"
            install_railway_cli && \
            login_railway && \
            create_railway_project && \
            configure_environment_variables && \
            build_docker_image && \
            test_local_deployment && \
            deploy_to_railway && \
            test_railway_deployment && \
            print_success "Complete Railway setup finished successfully!"
            ;;
        *)
            print_error "Unknown option: $1"
            show_help
            return 1
            ;;
    esac
}

# Run main function
main "$@"
