#!/bin/bash
#
# Validation script to verify directory structure compliance
# with Databricks project standards
#

set -e

echo "=========================================="
echo "Directory Structure Validation"
echo "=========================================="
echo ""

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check for required lowercase directories
echo "Checking required directories..."
required_dirs=("src" "notebooks" "sql" "configs" "test" "log" "data" "report" "documentation")
all_dirs_exist=true

for dir in "${required_dirs[@]}"; do
    if [ -d "$dir" ]; then
        echo -e "${GREEN}✓${NC} $dir/ exists"
    else
        echo -e "${RED}✗${NC} $dir/ missing"
        all_dirs_exist=false
    fi
done

echo ""

# Check for old capitalized directories (should not exist)
echo "Checking for old capitalized directories..."
old_dirs=("Log" "Data" "Report" "Documentation")
no_old_dirs=true

for dir in "${old_dirs[@]}"; do
    if [ -d "$dir" ]; then
        echo -e "${RED}✗${NC} Found old directory: $dir/ (should be lowercase)"
        no_old_dirs=false
    else
        echo -e "${GREEN}✓${NC} No $dir/ directory (correct - using lowercase)"
    fi
done

echo ""

# Verify config files reference lowercase directories
echo "Verifying configuration files..."
config_files=("configs/dev/config.yaml" "configs/prod/config.yaml")
configs_ok=true

for config in "${config_files[@]}"; do
    if [ -f "$config" ]; then
        if grep -q "log_directory: log/" "$config"; then
            echo -e "${GREEN}✓${NC} $config uses lowercase log directory"
        else
            echo -e "${RED}✗${NC} $config doesn't use lowercase log directory"
            configs_ok=false
        fi
    else
        echo -e "${YELLOW}⚠${NC} $config not found"
    fi
done

echo ""

# Check Python source for default log directory
echo "Verifying Python source code..."
if [ -f "src/utils/log_writer.py" ]; then
    if grep -q 'log_dir: str = "log"' "src/utils/log_writer.py"; then
        echo -e "${GREEN}✓${NC} LogWriter uses lowercase 'log' directory"
    else
        echo -e "${RED}✗${NC} LogWriter might be using capitalized directory"
        configs_ok=false
    fi
else
    echo -e "${YELLOW}⚠${NC} src/utils/log_writer.py not found"
fi

echo ""

# Check .gitignore
echo "Verifying .gitignore..."
if [ -f ".gitignore" ]; then
    if grep -q "log/\*\.log" ".gitignore" && grep -q "data/\*" ".gitignore"; then
        echo -e "${GREEN}✓${NC} .gitignore uses lowercase directories"
    else
        echo -e "${YELLOW}⚠${NC} .gitignore might need updating"
    fi
fi

echo ""

# Summary
echo "=========================================="
echo "Validation Summary"
echo "=========================================="

if $all_dirs_exist && $no_old_dirs && $configs_ok; then
    echo -e "${GREEN}✓ All checks passed!${NC}"
    echo "Directory structure complies with Databricks project standards."
    exit 0
else
    echo -e "${RED}✗ Some checks failed.${NC}"
    echo "Please review the errors above and fix the issues."
    exit 1
fi
