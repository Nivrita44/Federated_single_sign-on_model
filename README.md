# SAML 2.0 Federated Single Sign-On (SSO)

## Project Overview

This project implements a **SAML 2.0-based Federated Single Sign-On (SSO) system** using Keycloak as the Identity Provider (IdP) and Flask as the Service Provider (SP).

The system allows users to authenticate once through Keycloak and access two protected services without logging in again.

The project was developed as part of the **CSE 722 – Applied Cryptography** course at BRAC University.

## Objectives

- Implement a SAML 2.0-based federated authentication system.
- Configure Keycloak as the Identity Provider and Flask as the Service Provider.
- Establish trust through SAML metadata exchange.
- Use separate TLS and SAML certificates.
- Implement two protected services with Single Sign-On.
- Demonstrate Service Provider-initiated Single Logout.
- Analyze SAML messages using SAML-tracer and TLS traffic using Wireshark.

## Technologies Used

| Technology | Purpose |
|---|---|
| Keycloak 26.8.4 | Identity Provider |
| Flask | Service Provider |
| Python | Backend development |
| python3-saml 1.16.0 | SAML authentication |
| Docker & Docker Compose | Keycloak and Caddy deployment |
| Caddy | HTTPS reverse proxy |
| OpenSSL | Certificate generation |
| SAML-tracer | SAML message inspection |
| Wireshark | Network traffic analysis |

## System Architecture

The system consists of three main components:

1. **Identity Provider (Keycloak):** Authenticates users and generates signed SAML responses containing encrypted assertions.
2. **Service Provider (Flask):** Generates authentication requests, validates SAML responses, manages user sessions and provides access to protected services.
3. **Reverse Proxy (Caddy):** Provides HTTPS access to the IdP and SP.

### Application Endpoints

| Component | URL |
|---|---|
| Keycloak Administration | https://idp.example.com/admin/ |
| SP Homepage | https://sp.example.com |
| Service 1 | https://sp.example.com/service1 |
| Service 2 | https://sp.example.com/service2 |
| SP Metadata | https://sp.example.com/metadata |

## Project Structure

The project contains the following main directories and files:

- `sp/` – Flask Service Provider application, templates and SAML configuration.
- `tls/` – TLS certificates and related files.
- `certificates/` – SAML signing and encryption certificates.
- `idp/` – Identity Provider metadata.
- `proxy/` – Caddy reverse proxy configuration.
- `docker-compose.yml` – Docker service configuration.
- `README.md` – Project documentation.

## Prerequisites

Before running the project, install:

- Windows 11
- Git
- Docker Desktop with Docker Compose
- Python 3
- A web browser

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Nivrita44/Federated_single_sign-on_model.git
cd Federated_single_sign-on_model
```

### 2. Configure Hostnames

Open the Windows hosts file as Administrator:

```text
C:\Windows\System32\drivers\etc\hosts
```

Add the following entries:

```text
127.0.0.1 idp.example.com
127.0.0.1 sp.example.com
```

Save the file.

### 3. Provide Required Configuration and Certificates

Some sensitive configuration files and private keys are excluded from the repository.

Before starting the application, provide the required files securely, including:

- TLS certificates and corresponding private keys.
- SP SAML signing and encryption private key.
- SP SAML configuration file: `sp/saml/settings.json`.
- Required Keycloak realm and client configuration.

Do not commit private keys, passwords or other sensitive configuration files to GitHub.

### 4. Start Docker Services

From the project root directory, run:

```bash
docker compose up -d
```

This starts the Keycloak and Caddy services.

Check the running containers:

```bash
docker ps
```

### 5. Configure Keycloak

Open the Keycloak administration console:

https://idp.example.com/admin/

Complete the following configuration:

1. Create a realm named `CSE722`.
2. Create two test users, Alice and Bob.
3. Configure their usernames, email addresses and passwords.
4. Create a SAML client for the Flask Service Provider.
5. Configure the SP Entity ID as `https://sp.example.com`.
6. Configure the ACS endpoint as `https://sp.example.com/acs`.
7. Import the SP metadata into the Keycloak SAML client.
8. Configure signed authentication requests, signed assertions and encrypted assertions.
9. Ensure the certificates match the SP and IdP configurations.

The IdP Entity ID used in this implementation is:

```text
https://idp.example.com/realms/CSE722
```

### 6. Set Up the Flask Service Provider

Open a new terminal and navigate to the SP directory:

```bash
cd sp
```

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate it in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Start the Flask application:

```bash
python app.py
```

## Testing the Application

After completing the setup, open:

https://sp.example.com

### Authentication Test

1. Open Service 1 without an authenticated session.
2. Select the Keycloak login option.
3. Log in using Alice or Bob.
4. Verify that authentication is successful.
5. Check the displayed user identity and attributes.

### Single Sign-On Test

1. Authenticate through Service 1.
2. Open Service 2 in the same browser session.
3. Verify that access is granted without entering credentials again.

### Single Logout Test

1. Select the logout option.
2. Verify that the logout request is sent to Keycloak.
3. Check that the logout response is successfully processed.
4. Verify that the local session is cleared.

### SAML Message Analysis

Use the SAML-tracer browser extension to inspect:

- SAML AuthnRequest.
- SAML Response.
- Digital signatures.
- Encrypted assertions.
- LogoutRequest and LogoutResponse.

### TLS Traffic Analysis

Use Wireshark to capture network traffic through the Npcap Loopback Adapter.

The following display filters can be used:

```text
tls.handshake.type == 1 || tls.handshake.type == 2
```

```text
tls.record.content_type == 23
```

These filters help inspect TLS handshake packets and encrypted application data.

## Security Features

The implementation includes:

- HTTPS communication using TLS 1.3.
- Separate TLS certificates for the IdP and SP.
- Separate SAML certificate configuration.
- RSA-SHA256 digital signatures.
- AES-256-GCM assertion encryption.
- RSA-OAEP-MGF1P with SHA-256 for symmetric key encryption.
- SAML message validation and signature verification.
- Protected services requiring authentication.

## Limitations

- The project uses self-signed TLS certificates for local testing.
- The system is designed for an academic demonstration rather than production deployment.
- Required private keys and sensitive configuration files must be provided separately.

## Repository

GitHub Repository:

https://github.com/Nivrita44/Federated_single_sign-on_model

