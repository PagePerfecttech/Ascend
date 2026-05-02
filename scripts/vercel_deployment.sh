#!/bin/bash

# Vercel Deployment Automation Script
# This script automates common Vercel deployment tasks

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="ai-seo-agent-saas-frontend"
VERCEL_ORG_ID="${VERCEL_ORG_ID:-}"
VERCEL_PROJECT_ID="${VERCEL_PROJECT_ID:-}"
VERCEL_TOKEN="${VERCEL_TOKEN:-}"

# Functions
print_header() {
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}"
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

# Check prerequisites
check_prerequisites() {
    print_header "Checking Prerequisites"
    
    # Check if Vercel CLI is installed
    if ! command -v vercel &> /dev/null; then
        print_error "Vercel CLI not found. Installing..."
        npm install -g vercel
    else
        print_success "Vercel CLI found"
    fi
    
    # Check if Node.js is installed
    if ! command -v node &> /dev/null; then
        print_error "Node.js not found. Please install Node.js 18+"
        exit 1
    else
        print_success "Node.js found: $(node --version)"
    fi
    
    # Check if npm is installed
    if ! command -v npm &> /dev/null; then
        print_error "npm not found. Please install npm"
        exit 1
    else
        print_success "npm found: $(npm --version)"
    fi
    
    # Check if Git is installed
    if ! command -v git &> /dev/null; then
        print_error "Git not found. Please install Git"
        exit 1
    else
        print_success "Git found: $(git --version)"
    fi
}

# Authenticate with Vercel
authenticate_vercel() {
    print_header "Authenticating with Vercel"
    
    if [ -z "$VERCEL_TOKEN" ]; then
        print_warning "VERCEL_TOKEN not set. Please authenticate manually."
        vercel login
    else
        print_success "Using VERCEL_TOKEN from environment"
    fi
}

# Build project locally
build_project() {
    print_header "Building Project"
    
    print_info "Installing dependencies..."
    npm install
    
    print_info "Running build..."
    npm run build
    
    if [ $? -eq 0 ]; then
        print_success "Build completed successfully"
    else
        print_error "Build failed"
        exit 1
    fi
}

# Deploy to Vercel
deploy_to_vercel() {
    local environment=$1
    
    print_header "Deploying to Vercel ($environment)"
    
    case $environment in
        production)
            print_info "Deploying to production..."
            vercel --prod
            ;;
        preview)
            print_info "Deploying to preview..."
            vercel
            ;;
        *)
            print_error "Unknown environment: $environment"
            exit 1
            ;;
    esac
    
    if [ $? -eq 0 ]; then
        print_success "Deployment completed successfully"
    else
        print_error "Deployment failed"
        exit 1
    fi
}

# Get deployment status
get_deployment_status() {
    print_header "Getting Deployment Status"
    
    print_info "Fetching deployment status..."
    vercel list
}

# View deployment logs
view_deployment_logs() {
    print_header "Viewing Deployment Logs"
    
    print_info "Fetching deployment logs..."
    vercel logs
}

# Set environment variables
set_environment_variables() {
    local environment=$1
    
    print_header "Setting Environment Variables ($environment)"
    
    case $environment in
        development)
            print_info "Setting development environment variables..."
            vercel env add VITE_API_URL --environment development
            vercel env add VITE_ENVIRONMENT --environment development
            ;;
        preview)
            print_info "Setting preview environment variables..."
            vercel env add VITE_API_URL --environment preview
            vercel env add VITE_ENVIRONMENT --environment preview
            ;;
        production)
            print_info "Setting production environment variables..."
            vercel env add VITE_API_URL --environment production
            vercel env add VITE_ENVIRONMENT --environment production
            ;;
        *)
            print_error "Unknown environment: $environment"
            exit 1
            ;;
    esac
}

# List environment variables
list_environment_variables() {
    print_header "Listing Environment Variables"
    
    print_info "Fetching environment variables..."
    vercel env ls
}

# Rollback deployment
rollback_deployment() {
    print_header "Rolling Back Deployment"
    
    print_warning "This will rollback to the previous deployment"
    read -p "Are you sure? (y/n) " -n 1 -r
    echo
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_info "Rolling back..."
        vercel rollback
        print_success "Rollback completed"
    else
        print_info "Rollback cancelled"
    fi
}

# Run tests
run_tests() {
    print_header "Running Tests"
    
    print_info "Running unit tests..."
    npm run test
    
    if [ $? -eq 0 ]; then
        print_success "Tests passed"
    else
        print_error "Tests failed"
        exit 1
    fi
}

# Run linter
run_linter() {
    print_header "Running Linter"
    
    print_info "Running ESLint..."
    npm run lint
    
    if [ $? -eq 0 ]; then
        print_success "Linting passed"
    else
        print_error "Linting failed"
        exit 1
    fi
}

# Full deployment workflow
full_deployment() {
    local environment=$1
    
    print_header "Full Deployment Workflow ($environment)"
    
    # Check prerequisites
    check_prerequisites
    
    # Authenticate
    authenticate_vercel
    
    # Run tests
    run_tests
    
    # Run linter
    run_linter
    
    # Build project
    build_project
    
    # Deploy
    deploy_to_vercel $environment
    
    # Get status
    get_deployment_status
    
    print_success "Full deployment workflow completed"
}

# Display help
show_help() {
    cat << EOF
Vercel Deployment Automation Script

Usage: $0 [command] [options]

Commands:
    check-prerequisites     Check if all prerequisites are installed
    authenticate            Authenticate with Vercel
    build                   Build project locally
    deploy-preview          Deploy to preview environment
    deploy-production       Deploy to production environment
    status                  Get deployment status
    logs                    View deployment logs
    set-env [env]          Set environment variables (development|preview|production)
    list-env                List environment variables
    rollback                Rollback to previous deployment
    test                    Run tests
    lint                    Run linter
    full-deploy [env]       Full deployment workflow (preview|production)
    help                    Show this help message

Environment Variables:
    VERCEL_TOKEN           Vercel authentication token
    VERCEL_ORG_ID          Vercel organization ID
    VERCEL_PROJECT_ID      Vercel project ID

Examples:
    # Check prerequisites
    $0 check-prerequisites
    
    # Deploy to preview
    $0 deploy-preview
    
    # Deploy to production
    $0 deploy-production
    
    # Full deployment workflow
    $0 full-deploy production
    
    # Set environment variables
    $0 set-env production
    
    # View logs
    $0 logs

EOF
}

# Main script
main() {
    if [ $# -eq 0 ]; then
        show_help
        exit 0
    fi
    
    case "$1" in
        check-prerequisites)
            check_prerequisites
            ;;
        authenticate)
            authenticate_vercel
            ;;
        build)
            build_project
            ;;
        deploy-preview)
            deploy_to_vercel preview
            ;;
        deploy-production)
            deploy_to_vercel production
            ;;
        status)
            get_deployment_status
            ;;
        logs)
            view_deployment_logs
            ;;
        set-env)
            set_environment_variables "$2"
            ;;
        list-env)
            list_environment_variables
            ;;
        rollback)
            rollback_deployment
            ;;
        test)
            run_tests
            ;;
        lint)
            run_linter
            ;;
        full-deploy)
            full_deployment "$2"
            ;;
        help)
            show_help
            ;;
        *)
            print_error "Unknown command: $1"
            show_help
            exit 1
            ;;
    esac
}

# Run main function
main "$@"
