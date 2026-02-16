#!/bin/bash
#
# Setup script for dbricks-drools-poc project
# This script helps set up the development environment
#

set -e

echo "======================================"
echo "Databricks Project Setup"
echo "======================================"
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ ! -d ".pyvenv" ]; then
    python3 -m venv .pyvenv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source .pyvenv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo "✓ pip upgraded"
echo ""

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✓ .env file created"
    echo "⚠ Please update .env with your Databricks credentials"
else
    echo "✓ .env file already exists"
fi
echo ""

# Run tests to verify setup
echo "Running tests to verify setup..."
if [ -d "test" ]; then
    pytest test/ -v --tb=short
    test_result=$?
else
    echo "⚠ Test directory not found, skipping tests"
    test_result=0
fi

echo ""
if [ $test_result -eq 0 ]; then
    echo "======================================"
    echo "✓ Setup completed successfully!"
    echo "======================================"
    echo ""
    echo "Next steps:"
    echo "1. Update .env with your Databricks workspace URL"
    echo "2. Review configs/dev/config.yaml"
    echo "3. Authenticate with Databricks (OAuth U2M):"
    echo "     databricks auth login --host https://your-workspace.databricks.com"
    echo "4. Validate bundle: databricks bundle validate"
    echo "5. Deploy to dev: databricks bundle deploy -t dev"
    echo ""
    echo "To activate the virtual environment:"
    echo "  source .pyvenv/bin/activate"
    echo ""
else
    echo "======================================"
    echo "⚠ Setup completed with test failures"
    echo "======================================"
    echo "Please review the test output above"
fi
