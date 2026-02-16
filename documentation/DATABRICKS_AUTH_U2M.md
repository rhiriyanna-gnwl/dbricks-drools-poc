# Databricks OAuth U2M Authentication Guide

## Overview

This project uses **OAuth User-to-Machine (U2M) authentication** for Databricks CLI, which is the modern, secure, and recommended authentication method.

## Why OAuth U2M?

### Advantages over Personal Access Tokens

1. **Enhanced Security**
   - No long-lived tokens to manage
   - Automatic token rotation
   - Credentials never stored in plain text
   - Complies with enterprise security policies

2. **Better User Experience**
   - Browser-based authentication
   - Single Sign-On (SSO) support
   - Multi-factor authentication (MFA) support
   - No manual token generation

3. **Audit and Compliance**
   - Better audit trails
   - Centralized access management
   - Easy revocation through identity provider

## Setup Instructions

### First-Time Setup

1. **Install Databricks CLI** (if not already installed)
   ```bash
   pip install databricks-cli
   ```

2. **Authenticate with OAuth U2M**
   ```bash
   databricks auth login --host https://your-workspace.databricks.com
   ```

   This command will:
   - Open your default web browser
   - Redirect you to Databricks login page
   - Prompt you to authenticate with your credentials
   - Support SSO/MFA if configured
   - Store credentials securely in `~/.databrickscfg`

3. **Verify Authentication**
   ```bash
   # List workspace contents
   databricks workspace ls
   
   # View your authentication profiles
   databricks auth profiles
   
   # Show current profile
   databricks auth env
   ```

### Using Multiple Profiles

If you work with multiple Databricks workspaces:

```bash
# Login to dev workspace
databricks auth login --host https://dev-workspace.databricks.com --profile dev

# Login to prod workspace
databricks auth login --host https://prod-workspace.databricks.com --profile prod

# List all profiles
databricks auth profiles

# Use specific profile
export DATABRICKS_CONFIG_PROFILE=dev
databricks workspace ls

# Or use --profile flag
databricks workspace ls --profile prod
```

## Configuration Files

### ~/.databrickscfg

After authentication, credentials are stored in `~/.databrickscfg`:

```ini
[DEFAULT]
host = https://your-workspace.databricks.com
auth_type = oauth

[dev]
host = https://dev-workspace.databricks.com
auth_type = oauth

[prod]
host = https://prod-workspace.databricks.com
auth_type = oauth
```

### Project .env File

Your project `.env` file only needs:

```bash
ENVIRONMENT=dev
DATABRICKS_HOST=https://your-workspace.databricks.com
# No DATABRICKS_TOKEN needed!
```

## Databricks Asset Bundles (DAB)

### Using OAuth with DAB

The `databricks.yml` configuration automatically uses OAuth credentials:

```yaml
bundle:
  name: dbricks-drools-poc

workspace:
  host: ${DATABRICKS_HOST}
  # auth_type is automatically detected from ~/.databrickscfg

targets:
  dev:
    mode: development
    workspace:
      root_path: /Workspace/Users/${workspace.current_user.userName}/.bundle/${bundle.name}/${bundle.target}
```

### Deployment with OAuth

```bash
# Validate bundle
databricks bundle validate

# Deploy to dev (uses default/dev profile)
databricks bundle deploy -t dev

# Deploy to prod (uses prod profile)
DATABRICKS_CONFIG_PROFILE=prod databricks bundle deploy -t prod
```

## Troubleshooting

### Token Expired

OAuth tokens automatically refresh. If you encounter authentication errors:

```bash
# Re-authenticate
databricks auth login --host https://your-workspace.databricks.com

# Or clear and re-authenticate
databricks auth logout
databricks auth login --host https://your-workspace.databricks.com
```

### Browser Not Opening

If browser doesn't open automatically:

```bash
# Use manual token flow
databricks auth login --host https://your-workspace.databricks.com --no-browser

# Follow the URL and enter the code displayed
```

### Corporate Proxy/Firewall

If behind a corporate proxy:

```bash
# Set proxy environment variables
export HTTP_PROXY=http://proxy.company.com:8080
export HTTPS_PROXY=http://proxy.company.com:8080
export NO_PROXY=localhost,127.0.0.1

# Then authenticate
databricks auth login --host https://your-workspace.databricks.com
```

### Permission Issues

If you get permission errors:

1. **Check Profile**: Ensure you're using the correct profile
   ```bash
   databricks auth profiles
   echo $DATABRICKS_CONFIG_PROFILE
   ```

2. **Verify Workspace Access**: Confirm your user has access in Databricks Admin Console

3. **Re-authenticate**: Token may have expired
   ```bash
   databricks auth login --host https://your-workspace.databricks.com
   ```

## CI/CD Integration

### GitHub Actions

For CI/CD pipelines, use service principal authentication:

```yaml
# .github/workflows/deploy.yml
env:
  DATABRICKS_HOST: ${{ secrets.DATABRICKS_HOST }}
  DATABRICKS_CLIENT_ID: ${{ secrets.DATABRICKS_CLIENT_ID }}
  DATABRICKS_CLIENT_SECRET: ${{ secrets.DATABRICKS_CLIENT_SECRET }}

steps:
  - name: Deploy with Service Principal
    run: |
      databricks bundle deploy -t prod
```

### Service Principal Setup

```bash
# In Databricks Admin Console:
# 1. Create a service principal
# 2. Generate client ID and secret
# 3. Grant necessary permissions

# Store in GitHub Secrets:
DATABRICKS_HOST=https://your-workspace.databricks.com
DATABRICKS_CLIENT_ID=<service-principal-client-id>
DATABRICKS_CLIENT_SECRET=<service-principal-secret>
```

## Security Best Practices

1. **Never Commit Credentials**
   - `.env` is in `.gitignore`
   - `~/.databrickscfg` is user-specific
   - Use service principals for CI/CD

2. **Regular Re-authentication**
   - Re-authenticate periodically
   - Especially after security policy changes

3. **Principle of Least Privilege**
   - Request only necessary workspace permissions
   - Use separate service principals for different environments

4. **Monitor Access**
   - Review Databricks audit logs regularly
   - Monitor for unusual authentication patterns

## Migration from Token-Based Auth

If migrating from personal access tokens:

### 1. Remove Old Tokens from Configuration

```bash
# Edit ~/.databrickscfg and remove token entries
# Old format:
# [DEFAULT]
# host = https://your-workspace.databricks.com
# token = dapi...

# Remove token line
```

### 2. Remove Tokens from Environment

```bash
# Remove from .env file
# OLD: DATABRICKS_TOKEN=dapi...
# NEW: (remove this line)

# Remove from shell environment
unset DATABRICKS_TOKEN
```

### 3. Authenticate with OAuth

```bash
databricks auth login --host https://your-workspace.databricks.com
```

### 4. Revoke Old Tokens

1. Go to Databricks workspace
2. Click on your user profile → Settings
3. Navigate to Access Tokens
4. Revoke unused tokens

## Additional Resources

- [Databricks CLI Documentation](https://docs.databricks.com/dev-tools/cli/index.html)
- [OAuth Authentication Guide](https://docs.databricks.com/dev-tools/auth.html#oauth-user-to-machine-u2m-authentication)
- [Databricks Asset Bundles](https://docs.databricks.com/dev-tools/bundles/index.html)
- [Service Principal Authentication](https://docs.databricks.com/dev-tools/auth.html#service-principal-authentication)

## Support

For issues with OAuth authentication:
1. Check Databricks status page
2. Review corporate SSO configuration
3. Contact Databricks workspace administrator
4. Consult internal IT/security team for proxy/firewall issues
