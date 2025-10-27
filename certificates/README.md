# Certificate Generation and Management

This directory contains certificates and scripts for managing PyInj driver signatures.

## Self-Signed Certificate for Testing

Generate a self-signed certificate for testing purposes:

```powershell
# Create self-signed certificate
New-SelfSignedCertificate -DnsName "PyInj Test Certificate" -CertStoreLocation "cert:\LocalMachine\My" -KeySpec KeyExchange -KeyUsage DigitalSignature -KeyExportPolicy Exportable

# Export certificate
Export-Certificate -Cert "cert:\LocalMachine\My\$THUMBPRINT" -FilePath "pyinj_test.cer"

# Export private key
Export-PfxCertificate -Cert "cert:\LocalMachine\My\$THUMBPRINT" -FilePath "pyinj_test.pfx" -Password (ConvertTo-SecureString -String "password" -Force -AsPlainText)
```

## OpenSSL Certificate Generation

Generate certificates using OpenSSL:

```bash
# Generate private key
openssl genrsa -out pyinj_private.key 2048

# Generate certificate signing request
openssl req -new -key pyinj_private.key -out pyinj.csr

# Generate self-signed certificate
openssl x509 -req -days 365 -in pyinj.csr -signkey pyinj_private.key -out pyinj_cert.pem

# Convert to PFX for Windows
openssl pkcs12 -export -out pyinj_cert.pfx -inkey pyinj_private.key -in pyinj_cert.pem
```

## Driver Signing

Sign the compiled driver:

```cmd
# Test signing
signtool sign /v /s my /n "PyInj Test Certificate" pyinj_driver.sys

# Production signing
signtool sign /f pyinj_cert.pfx /p password /t http://timestamp.digicert.com pyinj_driver.sys

# Verify signature
signtool verify /v pyinj_driver.sys
```

## Certificate Verification

The PyInj injector will verify certificates before loading drivers:

- Check certificate validity period
- Verify certificate chain
- Match certificate fingerprint
- Check certificate usage

## Security Considerations

1. **Test Certificates**: Only use self-signed certificates for testing
2. **Production Certificates**: Use certificates from trusted CAs for production
3. **Certificate Storage**: Store private keys securely
4. **Certificate Rotation**: Rotate certificates regularly
5. **Revocation**: Monitor and revoke compromised certificates

## Certificate Files

- `pyinj_test.cer` - Test certificate (public key)
- `pyinj_test.pfx` - Test certificate with private key
- `pyinj_cert.pem` - PEM format certificate
- `pyinj_private.key` - Private key file

## Automated Certificate Management

Use the provided scripts for automated certificate management:

```bash
# Generate new certificate
./scripts/generate_cert.sh

# Sign driver
./scripts/sign_driver.sh pyinj_driver.sys

# Verify certificate
./scripts/verify_cert.sh pyinj_driver.sys
```