# Security Policy

## Overview

This repository is maintained by Emergence AI and provides the EmergenceWebVoyager benchmark - an enhanced framework for evaluating web agents with methodological rigor. We take the security of our systems and data seriously and appreciate the security community's efforts to responsibly disclose vulnerabilities.

For installation and usage instructions, see [README](README.md).

## Supported Versions

We provide security updates for the following versions:

| Version | Supported          |
| ------- | ------------------ |
| Latest  | :white_check_mark: |
| < Latest| :x:                |

We recommend always using the latest version from the main branch to ensure you have the most recent security patches.

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

### How to Report

1. **Email us at**: [security@emergence.ai](mailto:security@emergence.ai)

2. **Include the following information**:
   - Type of vulnerability (e.g., authentication bypass, injection, XSS, etc.)
   - Detailed description of the vulnerability
   - Step-by-step instructions to reproduce
   - Proof of concept (if applicable)
   - Potential impact and severity assessment
   - Your contact information for follow-up

3. **Response Timeline**:
   - **Initial Response**: Within 48 business hours
   - **Status Update**: Within 5 business days
   - **Resolution Timeline**: Varies based on severity
     - Critical: 7-14 days
     - High: 14-30 days
     - Medium: 30-60 days
     - Low: 60-90 days

### What to Expect

- We will acknowledge receipt of your vulnerability report
- We will provide an estimated timeline for resolution
- We will keep you informed of our progress
- We will credit you for the discovery (unless you prefer to remain anonymous)
- We request that you do not publicly disclose the vulnerability until we have had adequate time to address it

## Security Best Practices for Users

### Annotation Tool Security

The Annotation Tool is a FastAPI web application that requires careful security configuration:

#### Environment Variables Protection

- **Never commit `.env` files** to version control
- **Use environment variables** for all sensitive configuration
- **Restrict file permissions** on files containing secrets:
  ```bash
  chmod 600 .env
  ```
- The `.env` file should contain:
  - `TOOL_USERNAME` - List of authorized annotator usernames
  - `TOOL_PASSWORD` - Shared authentication password
  - `UPLOAD_TO_GCP` - Boolean flag for GCP integration
  - `OUTPUT_BUCKET_NAME` - GCP bucket name (if using GCP)
  - `OUTPUT_BUCKET_FOLDER` - Folder path within bucket

#### Authentication Best Practices

- **Use strong passwords** for `TOOL_PASSWORD` (minimum 16 characters, mixed case, numbers, special characters)
- **Rotate passwords regularly** (every 90 days recommended)
- **Limit username list** to only authorized annotators
- **Clear browser cookies** after annotation sessions on shared computers
- **Use HTTPS** in production (see Web Application Security below)

#### GCP Credential Management

If using Google Cloud Storage integration:

- **Never commit service account keys** to version control
- **Use service accounts** with minimum necessary permissions (Storage Object Creator/Viewer)
- **Restrict bucket access** to specific service accounts only
- **Set `GOOGLE_APPLICATION_CREDENTIALS`** environment variable to point to service account JSON file:
  ```bash
  export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account-key.json"
  chmod 600 /path/to/service-account-key.json
  ```
- **Enable bucket-level encryption** for sensitive annotation data
- **Configure bucket lifecycle policies** for automatic data retention management
- **Regularly audit IAM permissions** on GCP buckets

### Web Application Security

For production deployments of the Annotation Tool:

#### Network Security

- **Do not expose port 5000 directly** to the internet
- **Use a reverse proxy** (nginx, Traefik, Caddy) with TLS:
  ```nginx
  server {
      listen 443 ssl http2;
      server_name annotate.yourdomain.com;

      ssl_certificate /path/to/cert.pem;
      ssl_certificate_key /path/to/key.pem;

      location / {
          proxy_pass http://localhost:5000;
          proxy_set_header Host $host;
          proxy_set_header X-Real-IP $remote_addr;
      }
  }
  ```
- **Configure firewall rules** to restrict access:
  ```bash
  # Allow only from specific IP ranges
  sudo ufw allow from 192.168.1.0/24 to any port 5000
  ```
- **Use VPN or private networks** for internal annotation teams

#### Application Security

- **Run the FastAPI server** with limited user privileges (not as root)
- **Enable rate limiting** to prevent brute force attacks on login
- **Set secure cookie flags** in production:
  - `Secure` flag (HTTPS only)
  - `HttpOnly` flag (prevent XSS)
  - `SameSite=Strict` flag (prevent CSRF)
- **Keep dependencies updated**:
  ```bash
  uv pip compile pyproject.toml -o requirements.txt
  uv pip install -r requirements.txt --upgrade
  ```
- **Regularly scan for vulnerabilities**:
  ```bash
  pip install safety
  safety check -r requirements.txt
  ```

### Data Protection

#### Annotation Data Privacy

- **Understand what data is collected**: Annotation tool stores annotator usernames, task IDs, responses, and timestamps
- **Comply with data protection regulations** (GDPR, CCPA) if collecting personal information
- **Do not use personal/identifiable information** in task data without proper consent
- **Secure annotation output files** stored locally in the `data/` directory:
  ```bash
  chmod 700 AnnotationTool/data/
  chmod 600 AnnotationTool/data/*.json
  ```

#### Video and Task Data

- **Review privacy implications** of videos used for annotation
- **Ensure appropriate licensing** for task content and videos
- **Configure GCP bucket access controls** appropriately:
  - Public read for leaderboard videos (if intended)
  - Private/authenticated access for sensitive annotation materials
- **Do not include sensitive information** in publicly accessible task data

### Code Execution Security

#### Task Instantiation Script

The `tasks/instantiate_tasks.py` script uses `eval()` for dynamic data generation:

- **Only run with trusted template files** (`webvoyager_template.json`)
- **Do not accept user-provided templates** without review
- **Verify template integrity** before running:
  ```bash
  git diff tasks/webvoyager_template.json
  ```
- The script restricts `eval()` to safe functions (`datetime`, `timedelta`, custom helpers)
- **Never modify** the safe environment dictionary without security review

### GitHub Pages Leaderboard

The static leaderboard is publicly accessible:

- **Do not include sensitive data** in leaderboard files
- **Sanitize all user inputs** before including in static pages
- **Review commits** before pushing to main branch (triggers automatic deployment)
- **Verify HTTPS** is enabled for GitHub Pages:
  - Repository Settings → Pages → Enforce HTTPS

## Compliance

Emergence AI's infrastructure and development practices comply with:

- **SOC 2 Type II** requirements
- **GDPR** for EU data processing

These standards apply to Emergence AI's internal infrastructure and development practices. Users deploying the Annotation Tool are responsible for their own compliance obligations.

## Third-Party Dependencies

### Python Dependencies

The project includes third-party Python packages that are regularly scanned for vulnerabilities:

- FastAPI
- Google Cloud Storage client
- Uvicorn
- Jinja2
- Python Multipart

**Security Monitoring**:
- Monitor GitHub Dependabot alerts for this repository
- Update dependencies promptly when security patches are released
- Review the `pyproject.toml` file before adding new dependencies

### JavaScript Dependencies

The leaderboard uses client-side JavaScript. If you add external libraries:

- **Use Subresource Integrity (SRI)** for CDN-hosted scripts
- **Regularly update** JavaScript libraries
- **Scan for vulnerabilities** using tools like `npm audit` or Snyk

## Deployment Recommendations

### Development Environment

- Use the provided `.env-sample` as a template
- Never use production credentials in development
- Use a separate GCP bucket for testing
- Test authentication and authorization thoroughly

### Production Environment

- [ ] Enable HTTPS with valid SSL/TLS certificates
- [ ] Configure reverse proxy (nginx/Traefik/Caddy)
- [ ] Set up firewall rules to restrict access
- [ ] Use strong, unique passwords for `TOOL_PASSWORD`
- [ ] Configure GCP service account with minimal permissions
- [ ] Enable GCP bucket versioning and audit logging
- [ ] Set up monitoring and alerting for the FastAPI application
- [ ] Implement backup strategy for annotation data
- [ ] Document incident response procedures
- [ ] Conduct regular security reviews

## Incident Response

In the event of a security incident involving EmergenceWebVoyager:

1. **Immediately report it** to [security@emergence.ai](mailto:security@emergence.ai)
2. **Preserve evidence** where possible:
   - Application logs from `uvicorn`
   - GCP audit logs
   - Annotation data files
   - Screenshots of suspicious activity
3. **Document** all relevant details:
   - Timestamps (with timezone)
   - Affected systems and users
   - Actions taken
   - Potential data exposure
4. **Rotate credentials** if compromise is suspected:
   - Change `TOOL_PASSWORD`
   - Regenerate GCP service account keys
   - Clear all active sessions

## Known Security Considerations

### Current Limitations

1. **Cookie-based authentication** is simple but not as robust as session tokens with expiration
2. **Shared password** (`TOOL_PASSWORD`) means all annotators use the same credential
3. **No built-in rate limiting** on login attempts (add reverse proxy rate limiting)
4. **No audit logging** of annotation activities (consider adding)
5. **eval() usage** in task instantiation script (restricted to safe functions only)

### Planned Improvements

We welcome community contributions to address these limitations. See our issue tracker for planned security enhancements.

## Questions or Concerns

For any security questions or concerns, email: [security@emergence.ai](mailto:security@emergence.ai)

## Acknowledgments

We appreciate the security researchers and community members who help keep Emergence AI and our users safe. Responsible disclosure helps us maintain the security and integrity of our benchmarking systems.

---

**Last Updated**: March 2026
**Policy Owner**: Chief Information Security Officer (CISO)
**Review Cycle**: Quarterly
